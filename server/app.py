#!/usr/bin/env python3
"""
J.A.R.V.I.S. Mobile - Backend Server (Modo Turbo • Qwen 3.5 2B + Super Studio v2)
Servidor em Python puro (zero dependências pip) integrando:
  - Super Studio v2 (9 arquiteturas, 21 nichos, 36+ blocos, Fotos, Desfazer)
  - Propostas Comerciais + Mini-CRM de Clientes
  - Leitor OCR local de prints de cardápios (Tesseract PT-BR)
  - Super Memória (SQLite + Perfil + Resumo Automático + FTS5)
  - Link Personalizado + Prévia WhatsApp + Exportação ZIP + GitHub Pages
"""

import json
import mimetypes
import os
import sys
import urllib.error
import urllib.parse
import urllib.request
from http import HTTPStatus
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

SERVER_DIR = Path(__file__).resolve().parent
BASE_DIR = SERVER_DIR.parent
for p in (str(SERVER_DIR), str(BASE_DIR)):
    if p not in sys.path:
        sys.path.insert(0, p)

from agent import JarvisAgent
from github_publisher import get_github_status, publish_to_github_pages
from memory import MemoryStore
from projects import ProjectManager
from studio.ocr import extract_text_from_base64, get_ocr_status
from studio.skills.catalog import get_catalog_summary

UI_DIR = BASE_DIR / "ui"

HOST = os.environ.get("JARVIS_HOST", "127.0.0.1")
PORT = int(os.environ.get("JARVIS_PORT", "8000"))
LLM_URL = os.environ.get("JARVIS_LLM_URL", "http://127.0.0.1:8081").rstrip("/")
MODEL_NAME = os.environ.get("JARVIS_MODEL_NAME", "Qwen 3.5 2B")

MEMORY = MemoryStore()
PROJECTS = ProjectManager()
AGENT = JarvisAgent(LLM_URL, MODEL_NAME, MEMORY, PROJECTS)


def check_llm_online() -> bool:
    for endpoint in ("/health", "/v1/models"):
        try:
            req = urllib.request.Request(f"{LLM_URL}{endpoint}", method="GET")
            with urllib.request.urlopen(req, timeout=1.5) as resp:
                if resp.status == 200:
                    return True
        except Exception:
            continue
    return False


class JarvisHandler(BaseHTTPRequestHandler):
    protocol_version = "HTTP/1.1"

    def log_message(self, format_str, *args):
        print(f"[JARVIS] {self.address_string()} - {format_str % args}", flush=True)

    def read_json_body(self) -> dict:
        content_length = int(self.headers.get("Content-Length", "0"))
        raw = self.rfile.read(content_length) if content_length > 0 else b"{}"
        try:
            return json.loads(raw.decode("utf-8"))
        except json.JSONDecodeError:
            return {}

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
        try:
            self.wfile.write(chunk)
            self.wfile.flush()
        except (BrokenPipeError, ConnectionResetError, OSError):
            pass

    def do_GET(self):
        parsed = urllib.parse.urlparse(self.path)
        path = parsed.path

        if path == "/api/status":
            qs = urllib.parse.parse_qs(parsed.query)
            force_refresh = qs.get("refresh", ["0"])[0] == "1"
            self.send_json({
                "ok": True,
                "phase": 5,
                "llm_online": check_llm_online(),
                "model_name": MODEL_NAME,
                "projects_dir": str(PROJECTS.projects_dir),
                "github": get_github_status(force=force_refresh),
                "ocr": get_ocr_status(force=force_refresh),
                "memory": MEMORY.get_stats(),
                "crm": MEMORY.get_crm_summary(),
                "ocr_buffer_count": len(AGENT._ocr_buffer),
            })
            return

        if path == "/api/styles":
            self.send_json({
                "ok": True,
                "styles": MEMORY.list_custom_styles(),
            })
            return

        if path == "/api/crm":
            self.send_json({
                "ok": True,
                "clients": MEMORY.list_clients(),
                "summary": MEMORY.get_crm_summary(),
            })
            return

        if path == "/api/studio/catalog":
            self.send_json({"ok": True, "catalog": get_catalog_summary()})
            return

        if path == "/api/history":
            sid = MEMORY.get_active_session_id()
            msgs = MEMORY.get_recent_messages(sid, limit=30)
            self.send_json({"session_id": sid, "messages": msgs})
            return

        if path == "/api/memory":
            sid = MEMORY.get_active_session_id()
            self.send_json({
                "profile": MEMORY.get_profile(),
                "summary": MEMORY.get_latest_summary(sid),
                "styles": MEMORY.list_custom_styles(),
                "stats": MEMORY.get_stats(),
            })
            return

        if path == "/api/projects":
            self.send_json({
                "projects": PROJECTS.list_projects(),
                "projects_dir": str(PROJECTS.projects_dir),
            })
            return

        if path.startswith("/api/projects/") and path.endswith("/zip"):
            slug = urllib.parse.unquote(path[len("/api/projects/"):-len("/zip")]).strip("/")
            try:
                zip_bytes = PROJECTS.export_zip(slug)
                self.send_response(HTTPStatus.OK)
                self.send_header("Content-Type", "application/zip")
                self.send_header("Content-Disposition", f'attachment; filename="{slug}.zip"')
                self.send_header("Content-Length", str(len(zip_bytes)))
                self.end_headers()
                self.wfile.write(zip_bytes)
            except Exception as exc:
                self.send_json({"ok": False, "error": str(exc)}, status=404)
            return

        if path.startswith("/api/projects/") and path.endswith("/meta"):
            slug = urllib.parse.unquote(path[len("/api/projects/"):-len("/meta")]).strip("/")
            meta = PROJECTS.load_meta(slug)
            if not meta:
                self.send_json({"ok": False, "error": "Projeto não encontrado"}, status=404)
                return
            self.send_json({"ok": True, "meta": meta, "history_count": PROJECTS.history_count(slug)})
            return

        if path.startswith("/preview/"):
            rel = urllib.parse.unquote(path[len("/preview/"):]).lstrip("/")
            if not rel or rel.endswith("/"):
                rel = rel + "index.html"
            target = (PROJECTS.projects_dir / rel).resolve()
            try:
                target.relative_to(PROJECTS.projects_dir.resolve())
            except ValueError:
                self.send_error(HTTPStatus.FORBIDDEN, "Acesso negado")
                return
            if target.is_dir():
                target = target / "index.html"
            self.serve_file(target)
            return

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
            new_sid = MEMORY.start_new_session()
            AGENT.clear_ocr_buffer()
            self.send_json({"ok": True, "session_id": new_sid})
            return

        if path == "/api/crm":
            body = self.read_json_body()
            name = str(body.get("name") or "").strip()
            if not name:
                self.send_json({"ok": False, "error": "Informe o nome do cliente"}, status=400)
                return
            saved = MEMORY.upsert_client(
                name=name,
                business=str(body.get("business") or ""),
                whatsapp=str(body.get("whatsapp") or ""),
                project_slug=str(body.get("project_slug") or ""),
                site_url=str(body.get("site_url") or ""),
                price=body.get("price", 0),
                recurring=body.get("recurring", 0),
                status=str(body.get("status") or "negotiating"),
                renewal_date=str(body.get("renewal_date") or ""),
                notes=str(body.get("notes") or ""),
                client_id=body.get("id"),
            )
            self.send_json({"ok": True, "client": saved, "clients": MEMORY.list_clients(), "summary": MEMORY.get_crm_summary()})
            return

        if path == "/api/ocr":
            body = self.read_json_body()
            image_b64 = str(body.get("image") or "")
            filename = str(body.get("filename") or "print.png")
            if not image_b64:
                self.send_json({"ok": False, "error": "Nenhuma imagem enviada"}, status=400)
                return
            try:
                res = extract_text_from_base64(image_b64, filename=filename)
                buf_count = 0
                if res.get("text"):
                    buf_count = AGENT.push_ocr_text(res["text"])
                res["buffer_count"] = buf_count
                self.send_json(res)
            except Exception as exc:
                self.send_json({"ok": False, "error": str(exc)}, status=400)
            return

        if path == "/api/ocr/clear":
            AGENT.clear_ocr_buffer()
            self.send_json({"ok": True})
            return

        if path == "/api/memory":
            body = self.read_json_body()
            key = str(body.get("key") or "").strip()
            value = str(body.get("value") or "").strip()
            if not key or not value:
                self.send_json({"error": "Informe 'key' e 'value'"}, status=400)
                return
            MEMORY.set_profile_fact(key, value)
            self.send_json({"ok": True, "profile": MEMORY.get_profile()})
            return

        if path.startswith("/api/projects/") and path.endswith("/undo"):
            slug = urllib.parse.unquote(path[len("/api/projects/"):-len("/undo")]).strip("/")
            try:
                updated = PROJECTS.undo_project(slug)
                self.send_json({"ok": True, "meta": updated, "history_count": PROJECTS.history_count(slug)})
            except Exception as exc:
                self.send_json({"ok": False, "error": str(exc)}, status=400)
            return

        if path.startswith("/api/projects/") and path.endswith("/upload"):
            slug = urllib.parse.unquote(path[len("/api/projects/"):-len("/upload")]).strip("/")
            body = self.read_json_body()
            try:
                updated = PROJECTS.save_project_image(
                    slug=slug,
                    image_b64=str(body.get("image") or ""),
                    role=str(body.get("role") or "logo"),
                    item_index=body.get("item_index"),
                    filename=str(body.get("filename") or "photo.jpg"),
                )
                self.send_json({"ok": True, "meta": updated, "history_count": PROJECTS.history_count(slug)})
            except Exception as exc:
                self.send_json({"ok": False, "error": str(exc)}, status=400)
            return

        if path.startswith("/api/projects/") and path.endswith("/link"):
            slug = urllib.parse.unquote(path[len("/api/projects/"):-len("/link")]).strip("/")
            body = self.read_json_body()
            try:
                updated = PROJECTS.configure_link(
                    slug=slug,
                    custom_repo_name=body.get("custom_link") or body.get("repo_name"),
                    seo_title=body.get("seo_title"),
                    seo_description=body.get("seo_description"),
                )
                self.send_json({"ok": True, "meta": updated})
            except Exception as exc:
                self.send_json({"ok": False, "error": str(exc)}, status=400)
            return

        if path.startswith("/api/projects/") and path.endswith("/publish"):
            slug = urllib.parse.unquote(path[len("/api/projects/"):-len("/publish")]).strip("/")
            body = self.read_json_body()
            try:
                result = publish_to_github_pages(
                    PROJECTS,
                    slug=slug,
                    repo_name=body.get("repo_name") or body.get("custom_link"),
                )
                self.send_json(result)
            except Exception as exc:
                self.send_json({"ok": False, "error": str(exc)}, status=400)
            return

        if path == "/api/chat":
            self.handle_chat()
            return

        self.send_error(HTTPStatus.NOT_FOUND, "Rota não encontrada")

    def do_DELETE(self):
        parsed = urllib.parse.urlparse(self.path)
        path = parsed.path

        if path.startswith("/api/memory/"):
            key = urllib.parse.unquote(path[len("/api/memory/"):]).strip()
            deleted = MEMORY.delete_profile_fact(key)
            self.send_json({"ok": deleted, "profile": MEMORY.get_profile()})
            return

        if path.startswith("/api/crm/"):
            cid_str = urllib.parse.unquote(path[len("/api/crm/"):]).strip()
            try:
                deleted = MEMORY.delete_client(int(cid_str))
            except ValueError:
                deleted = False
            self.send_json({"ok": deleted, "clients": MEMORY.list_clients(), "summary": MEMORY.get_crm_summary()})
            return

        if path.startswith("/api/styles/"):
            sname = urllib.parse.unquote(path[len("/api/styles/"):]).strip("/")
            deleted = MEMORY.delete_custom_style(sname)
            self.send_json({"ok": deleted, "styles": MEMORY.list_custom_styles()})
            return

        if path.startswith("/api/projects/"):
            slug = urllib.parse.unquote(path[len("/api/projects/"):]).strip("/")
            deleted = PROJECTS.delete_project(slug)
            self.send_json({"ok": deleted, "projects": PROJECTS.list_projects()})
            return

        self.send_error(HTTPStatus.NOT_FOUND, "Rota não encontrada")

    def handle_chat(self):
        body = self.read_json_body()
        user_message = str(body.get("message") or "").strip()
        if not user_message:
            self.send_json({"error": "Mensagem vazia"}, status=400)
            return

        self.send_response(HTTPStatus.OK)
        self.send_header("Content-Type", "text/event-stream; charset=utf-8")
        self.send_header("Cache-Control", "no-cache")
        self.send_header("Connection", "close")
        self.end_headers()

        try:
            AGENT.handle_chat(user_message, self.send_sse)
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
    gh = get_github_status()
    ocr = get_ocr_status()
    crm = MEMORY.get_crm_summary()
    styles = MEMORY.list_custom_styles()
    print("=" * 60, flush=True)
    print("  J.A.R.V.I.S. MOBILE - FASE 5 (SUPER STUDIO NEURAL) ONLINE", flush=True)
    print(f"  Interface : http://{HOST}:{PORT}", flush=True)
    print(f"  Motor IA  : {LLM_URL} ({MODEL_NAME})", flush=True)
    print(f"  Projetos  : {PROJECTS.projects_dir}", flush=True)
    print(f"  Memória   : {MEMORY.db_path} ({crm['total_clients']} CRM | {len(styles)} estilos)", flush=True)
    print(f"  GitHub    : {gh['message']}", flush=True)
    print(f"  OCR/PDF   : {ocr['message']}", flush=True)
    print("=" * 60, flush=True)
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\n[JARVIS] Encerrando servidor web...", flush=True)
    finally:
        server.server_close()


if __name__ == "__main__":
    main()
