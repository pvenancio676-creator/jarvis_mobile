#!/usr/bin/env python3
"""
J.A.R.V.I.S. Mobile - Backend Server (Fase 1)
Servidor leve em Python puro (apenas biblioteca padrão, zero dependências pip)
para máxima estabilidade e baixo consumo de RAM no Termux/Android.
"""

import json
import mimetypes
import os
import threading
import urllib.error
import urllib.parse
import urllib.request
from http import HTTPStatus
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
UI_DIR = BASE_DIR / "ui"

HOST = os.environ.get("JARVIS_HOST", "127.0.0.1")
PORT = int(os.environ.get("JARVIS_PORT", "8000"))
LLM_URL = os.environ.get("JARVIS_LLM_URL", "http://127.0.0.1:8081").rstrip("/")
MODEL_NAME = os.environ.get("JARVIS_MODEL_NAME", "Qwen 2.5 3B")

SYSTEM_PROMPT = (
    "Você é o J.A.R.V.I.S., um assistente pessoal inteligente rodando localmente no celular "
    "Android do usuário. Responda sempre em português do Brasil, de forma clara, direta, "
    "educada e com leve toque tecnológico/profissional. Você ajuda o usuário a planejar e "
    "criar sites, cardápios digitais, ideias de negócio e automações. Seja objetivo para "
    "oferecer respostas rápidas no celular."
)

MAX_HISTORY_MESSAGES = 12
history_lock = threading.Lock()
conversation_history = []


def resolve_projects_dir() -> Path:
    """Usa /sdcard/JarvisProjetos se disponível e gravável; senão usa ./projects."""
    env_dir = os.environ.get("JARVIS_PROJECTS_DIR")
    candidates = []
    if env_dir:
        candidates.append(Path(env_dir))
    candidates.append(Path("/sdcard/JarvisProjetos"))
    candidates.append(BASE_DIR / "projects")

    for path in candidates:
        try:
            path.mkdir(parents=True, exist_ok=True)
            test_file = path / ".jarvis_write_test"
            test_file.write_text("ok", encoding="utf-8")
            test_file.unlink(missing_ok=True)
            return path
        except OSError:
            continue

    fallback = BASE_DIR / "projects"
    fallback.mkdir(parents=True, exist_ok=True)
    return fallback


PROJECTS_DIR = resolve_projects_dir()


def check_llm_online() -> bool:
    """Verifica se o llama-server local está respondendo."""
    for endpoint in ("/health", "/v1/models"):
        try:
            req = urllib.request.Request(f"{LLM_URL}{endpoint}", method="GET")
            with urllib.request.urlopen(req, timeout=1.5) as resp:
                if resp.status == 200:
                    return True
        except Exception:
            continue
    return False


def list_projects():
    """Lista projetos que possuem um arquivo index.html na pasta de projetos."""
    items = []
    if not PROJECTS_DIR.exists():
        return items

    for entry in sorted(PROJECTS_DIR.iterdir(), key=lambda p: p.stat().st_mtime, reverse=True):
        if entry.is_dir() and (entry / "index.html").is_file():
            items.append({
                "slug": entry.name,
                "name": entry.name.replace("-", " ").replace("_", " ").title(),
                "path": str(entry),
            })
    return items


class JarvisHandler(BaseHTTPRequestHandler):
    protocol_version = "HTTP/1.1"

    def log_message(self, format_str, *args):
        # Log limpo no terminal do Termux
        print(f"[JARVIS] {self.address_string()} - {format_str % args}", flush=True)

    def send_json(self, data: dict, status: int = 200):
        body = json.dumps(data, ensure_ascii=False).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(body)

    def serve_file(self, file_path: Path):
        if not file_path.is_file():
            self.send_error(HTTPStatus.NOT_FOUND, "Arquivo não encontrado")
            return

        mime_type, _ = mimetypes.guess_type(str(file_path))
        if not mime_type:
            mime_type = "application/octet-stream"
        if mime_type.startswith("text/") or mime_type in ("application/javascript", "application/json"):
            content_type = f"{mime_type}; charset=utf-8"
        else:
            content_type = mime_type

        data = file_path.read_bytes()
        self.send_response(HTTPStatus.OK)
        self.send_header("Content-Type", content_type)
        self.send_header("Content-Length", str(len(data)))
        self.send_header("Cache-Control", "no-cache")
        self.end_headers()
        self.wfile.write(data)

    def send_sse(self, payload: dict):
        chunk = f"data: {json.dumps(payload, ensure_ascii=False)}\n\n".encode("utf-8")
        self.wfile.write(chunk)
        self.wfile.flush()

    def do_GET(self):
        parsed = urllib.parse.urlparse(self.path)
        path = parsed.path

        if path == "/api/status":
            self.send_json({
                "ok": True,
                "llm_online": check_llm_online(),
                "model_name": MODEL_NAME,
                "projects_dir": str(PROJECTS_DIR),
                "phase": 1,
            })
            return

        if path == "/api/projects":
            self.send_json({"projects": list_projects(), "projects_dir": str(PROJECTS_DIR)})
            return

        if path.startswith("/preview/"):
            rel = urllib.parse.unquote(path[len("/preview/"):]).lstrip("/")
            if not rel or rel.endswith("/"):
                rel = rel + "index.html"
            target = (PROJECTS_DIR / rel).resolve()
            try:
                target.relative_to(PROJECTS_DIR.resolve())
            except ValueError:
                self.send_error(HTTPStatus.FORBIDDEN, "Acesso negado")
                return
            if target.is_dir():
                target = target / "index.html"
            self.serve_file(target)
            return

        # Arquivos estáticos da UI PWA
        if path == "/":
            self.serve_file(UI_DIR / "index.html")
            return

        ui_target = (UI_DIR / path.lstrip("/")).resolve()
        try:
            ui_target.relative_to(UI_DIR.resolve())
        except ValueError:
            self.send_error(HTTPStatus.FORBIDDEN, "Acesso negado")
            return

        self.serve_file(ui_target)

    def do_POST(self):
        parsed = urllib.parse.urlparse(self.path)
        path = parsed.path

        if path == "/api/reset":
            with history_lock:
                conversation_history.clear()
            self.send_json({"ok": True})
            return

        if path == "/api/chat":
            self.handle_chat()
            return

        self.send_error(HTTPStatus.NOT_FOUND, "Rota não encontrada")

    def handle_chat(self):
        content_length = int(self.headers.get("Content-Length", "0"))
        raw_body = self.rfile.read(content_length) if content_length > 0 else b"{}"
        try:
            body = json.loads(raw_body.decode("utf-8"))
        except json.JSONDecodeError:
            self.send_json({"error": "JSON inválido"}, status=400)
            return

        user_message = (body.get("message") or "").strip()
        if not user_message:
            self.send_json({"error": "Mensagem vazia"}, status=400)
            return

        # Configura resposta SSE em tempo real
        self.send_response(HTTPStatus.OK)
        self.send_header("Content-Type", "text/event-stream; charset=utf-8")
        self.send_header("Cache-Control", "no-cache")
        self.send_header("Connection", "close")
        self.end_headers()

        try:
            self.send_sse({
                "type": "status",
                "state": "thinking",
                "message": "Analisando comando...",
                "step": "Lendo contexto",
            })

            with history_lock:
                messages = [{"role": "system", "content": SYSTEM_PROMPT}]
                messages.extend(conversation_history[-MAX_HISTORY_MESSAGES:])
                messages.append({"role": "user", "content": user_message})

            payload = json.dumps({
                "model": MODEL_NAME,
                "messages": messages,
                "temperature": 0.6,
                "max_tokens": 768,
                "stream": True,
            }).encode("utf-8")

            req = urllib.request.Request(
                f"{LLM_URL}/v1/chat/completions",
                data=payload,
                headers={"Content-Type": "application/json"},
                method="POST",
            )

            self.send_sse({
                "type": "status",
                "state": "working",
                "message": f"Consultando {MODEL_NAME}...",
                "step": "Processamento local",
            })

            full_reply = []
            with urllib.request.urlopen(req, timeout=180) as resp:
                for raw_line in resp:
                    line = raw_line.decode("utf-8", errors="ignore").strip()
                    if not line or not line.startswith("data:"):
                        continue
                    data_str = line[5:].strip()
                    if data_str == "[DONE]":
                        break
                    try:
                        chunk = json.loads(data_str)
                        delta = chunk.get("choices", [{}])[0].get("delta", {})
                        token = delta.get("content")
                        if token:
                            full_reply.append(token)
                            self.send_sse({"type": "token", "content": token})
                    except json.JSONDecodeError:
                        continue

            reply_text = "".join(full_reply).strip()
            if reply_text:
                with history_lock:
                    conversation_history.append({"role": "user", "content": user_message})
                    conversation_history.append({"role": "assistant", "content": reply_text})
                    if len(conversation_history) > MAX_HISTORY_MESSAGES * 2:
                        del conversation_history[:-MAX_HISTORY_MESSAGES * 2]

            self.send_sse({"type": "done"})

        except urllib.error.URLError:
            self.send_sse({
                "type": "error",
                "message": (
                    "O motor Qwen (llama-server) ainda está iniciando ou não está rodando. "
                    "Aguarde alguns segundos e tente novamente."
                ),
            })
        except Exception as exc:
            self.send_sse({
                "type": "error",
                "message": f"Erro interno ao processar comando: {exc}",
            })


def main():
    server = ThreadingHTTPServer((HOST, PORT), JarvisHandler)
    print("=" * 48, flush=True)
    print("  J.A.R.V.I.S. MOBILE - FASE 1 ONLINE", flush=True)
    print(f"  Interface: http://{HOST}:{PORT}", flush=True)
    print(f"  Motor IA : {LLM_URL} ({MODEL_NAME})", flush=True)
    print(f"  Projetos : {PROJECTS_DIR}", flush=True)
    print("=" * 48, flush=True)
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\n[JARVIS] Encerrando servidor web...", flush=True)
    finally:
        server.server_close()


if __name__ == "__main__":
    main()
