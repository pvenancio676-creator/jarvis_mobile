#!/usr/bin/env python3
"""
J.A.R.V.I.S. Mobile - Coordenador de Ferramentas & Memória (Fase 2)
Projetado especificamente para funcionar com alta precisão no Qwen 2.5 3B.
"""

import json
import re
import threading
import urllib.error
import urllib.request
from typing import Any, Callable, Dict, List, Optional

from github_publisher import get_github_status, publish_to_github_pages
from memory import MemoryStore
from projects import ProjectManager

ACTION_TAG_OPEN = "<jarvis_action>"
ACTION_TAG_CLOSE = "</jarvis_action>"

BASE_SYSTEM_PROMPT = """Você é o J.A.R.V.I.S., assistente pessoal rodando localmente no celular Android do usuário.
Responda sempre em português do Brasil, de forma clara, direta, educada e profissional.
Você ajuda a criar sites, cardápios digitais, gerenciar memória e publicar no GitHub Pages.

FERRAMENTAS DISPONÍVEIS:
Quando o usuário pedir para EXECUTAR uma ação (salvar na memória, criar/editar site ou cardápio, abrir preview, publicar no GitHub), responda com uma frase curta e inclua EXATAMENTE UM bloco <jarvis_action>JSON</jarvis_action>.
Nunca invente comandos git ou códigos longos quando puder usar uma ferramenta.

Formato das ferramentas:
1) Salvar fato permanente na memória do usuário:
<jarvis_action>{"tool":"save_memory","args":{"key":"whatsapp","value":"11999999999"}}</jarvis_action>

2) Criar site ou cardápio digital (abre o preview automaticamente):
<jarvis_action>{"tool":"create_site","args":{"name":"Hamburgueria Brasa","type":"cardapio","tagline":"Artesanais na brasa","primary_color":"#f97316","mode":"dark","whatsapp":"11999999999","items":[{"name":"Brasa Clássico","desc":"Blend 180g, cheddar e bacon","price":"R$ 32,00","category":"Burgers"}]}}</jarvis_action>
(Use "type":"cardapio" para cardápios ou "type":"site" para sites/landing pages. Crie de 3 a 6 itens realistas se o usuário não listar.)

3) Editar um projeto existente (cor, título, whatsapp, preços, novos itens ou texto):
<jarvis_action>{"tool":"update_site","args":{"slug":"hamburgueria-brasa","primary_color":"#ef4444","update_item_price":{"name":"Brasa Clássico","price":"R$ 35,00"},"add_items":[{"name":"Batata Rústica","desc":"Porção 300g","price":"R$ 18,00","category":"Porções"}]}}</jarvis_action>

4) Abrir preview de um projeto existente:
<jarvis_action>{"tool":"open_preview","args":{"slug":"hamburgueria-brasa"}}</jarvis_action>

5) Publicar ou atualizar projeto no GitHub Pages (o sistema faz git e ativa o link sozinho):
<jarvis_action>{"tool":"publish_github","args":{"slug":"hamburgueria-brasa"}}</jarvis_action>

6) Listar projetos salvos:
<jarvis_action>{"tool":"list_projects","args":{}}</jarvis_action>

Se o usuário estiver apenas conversando ou tirando dúvidas, responda normalmente SEM <jarvis_action>."""


class JarvisAgent:
    def __init__(
        self,
        llm_url: str,
        model_name: str,
        memory: MemoryStore,
        projects: ProjectManager,
    ):
        self.llm_url = llm_url.rstrip("/")
        self.model_name = model_name
        self.memory = memory
        self.projects = projects
        self._summary_lock = threading.Lock()

    def _build_dynamic_context(self, session_id: str, user_message: str, recent_ids: List[int]) -> str:
        sections = []

        # 1. Perfil permanente
        profile = self.memory.get_profile()
        if profile:
            lines = [f"- {p['key']}: {p['value']}" for p in profile[:12]]
            sections.append("MEMÓRIA DE PERFIL DO USUÁRIO:\n" + "\n".join(lines))

        # 2. Resumo da sessão atual
        summary = self.memory.get_latest_summary(session_id)
        if summary and summary.get("summary"):
            sections.append("RESUMO DA CONVERSA ANTERIOR:\n" + summary["summary"])

        # 3. Memória longa pesquisável (SQLite FTS5)
        long_term = self.memory.search_long_term(user_message, exclude_ids=recent_ids, limit=3)
        if long_term:
            lt_lines = []
            for item in long_term:
                snippet = item["content"].replace("\n", " ")[:180]
                lt_lines.append(f"- [{item['role']}]: {snippet}")
            sections.append("LEMBRANÇAS RELEVANTES DE CONVERSAS PASSADAS:\n" + "\n".join(lt_lines))

        # 4. Projetos existentes + fichas técnicas resumidas
        proj_list = self.projects.list_projects()
        if proj_list:
            p_lines = []
            for p in proj_list[:8]:
                gh_tag = f" | online: {p['pages_url']}" if p.get("pages_url") else " | ainda local"
                p_lines.append(f"- slug='{p['slug']}' ({p['type']}): {p['name']}{gh_tag}")
            sections.append("PROJETOS EXISTENTES (use o slug exato ao editar/publicar):\n" + "\n".join(p_lines))

        if not sections:
            return BASE_SYSTEM_PROMPT

        return BASE_SYSTEM_PROMPT + "\n\n---\nCONTEXTO ATUAL:\n" + "\n\n".join(sections)

    def _extract_action(self, text: str) -> Optional[Dict[str, Any]]:
        """Extrai JSON de ação dentro de <jarvis_action>...</jarvis_action> ou bloco json com 'tool'."""
        match = re.search(r"<jarvis_action>\s*(\{[\s\S]*?\})\s*</jarvis_action>", text)
        if match:
            try:
                return json.loads(match.group(1))
            except json.JSONDecodeError:
                pass

        # Fallback: tag aberta sem fechar
        if ACTION_TAG_OPEN in text:
            after = text.split(ACTION_TAG_OPEN, 1)[1].strip()
            brace_match = re.search(r"(\{[\s\S]*\})", after)
            if brace_match:
                try:
                    return json.loads(brace_match.group(1))
                except json.JSONDecodeError:
                    pass

        # Fallback: bloco ```json { "tool": ... } ```
        code_match = re.search(r"```(?:json)?\s*(\{[\s\S]*?\"tool\"[\s\S]*?\})\s*```", text)
        if code_match:
            try:
                return json.loads(code_match.group(1))
            except json.JSONDecodeError:
                pass

        return None

    def _strip_action_blocks(self, text: str) -> str:
        cleaned = re.sub(r"<jarvis_action>[\s\S]*?(?:</jarvis_action>|$)", "", text)
        cleaned = re.sub(r"```(?:json)?\s*\{[\s\S]*?\"tool\"[\s\S]*?\}\s*```", "", cleaned)
        return cleaned.strip()

    def _resolve_slug(self, raw_slug: str) -> str:
        projects = self.projects.list_projects()
        if not projects:
            return raw_slug
        if raw_slug:
            norm = raw_slug.strip().lower()
            for p in projects:
                if p["slug"].lower() == norm or norm in p["slug"].lower() or norm in p["name"].lower():
                    return p["slug"]
        # Se não informou slug, usa o projeto mais recente (exceto demo-preview se houver outro)
        for p in projects:
            if p["slug"] != "demo-preview":
                return p["slug"]
        return projects[0]["slug"]

    def _execute_action(self, action: Dict[str, Any], emit: Callable[[Dict[str, Any]], None]) -> str:
        tool = str(action.get("tool") or "").strip().lower()
        args = action.get("args") if isinstance(action.get("args"), dict) else {}

        if tool == "save_memory":
            key = str(args.get("key") or "nota").strip()
            value = str(args.get("value") or "").strip()
            if not value:
                return "Não encontrei o valor para salvar na memória."
            emit({"type": "status", "state": "working", "message": "Gravando na Super Memória...", "step": f"Memória: {key}"})
            self.memory.set_profile_fact(key, value)
            emit({"type": "memory_updated"})
            return f"Anotado na minha Super Memória permanente: **{key}** = `{value}`."

        if tool == "create_site":
            name = str(args.get("name") or "Novo Projeto").strip()
            ptype = str(args.get("type") or "cardapio").strip().lower()
            emit({"type": "status", "state": "working", "message": f"Criando {name}...", "step": "Montando HTML & Ficha Técnica"})

            # Usa WhatsApp salvo no perfil se o usuário não informou
            whatsapp = str(args.get("whatsapp") or "").strip()
            if not whatsapp:
                for fact in self.memory.get_profile():
                    if "whats" in fact["key"] or "telefone" in fact["key"] or "celular" in fact["key"]:
                        whatsapp = fact["value"]
                        break

            spec = self.projects.create_site(
                name=name,
                project_type=ptype,
                tagline=str(args.get("tagline") or ""),
                description=str(args.get("description") or ""),
                primary_color=str(args.get("primary_color") or ""),
                bg_color=str(args.get("bg_color") or ""),
                mode=str(args.get("mode") or "dark"),
                whatsapp=whatsapp,
                cta_text=str(args.get("cta_text") or ""),
                items=args.get("items") if isinstance(args.get("items"), list) else None,
                custom_html=str(args.get("html") or ""),
                slug=str(args.get("slug") or ""),
            )
            emit({"type": "preview_ready", "slug": spec["slug"], "name": spec["name"]})
            return (
                f"Pronto! Criei **{spec['name']}** (`{spec['slug']}`) e já abri o Preview ao vivo na sua tela.\n"
                f"Se quiser mudar cores, preços, adicionar itens ou publicar no GitHub Pages, é só me falar!"
            )

        if tool == "update_site":
            slug = self._resolve_slug(str(args.get("slug") or ""))
            emit({"type": "status", "state": "working", "message": f"Atualizando {slug}...", "step": "Editando projeto"})
            spec = self.projects.update_site(
                slug=slug,
                name=args.get("name"),
                tagline=args.get("tagline"),
                primary_color=args.get("primary_color"),
                bg_color=args.get("bg_color"),
                mode=args.get("mode"),
                whatsapp=args.get("whatsapp"),
                add_items=args.get("add_items") if isinstance(args.get("add_items"), list) else None,
                update_item_price=args.get("update_item_price") if isinstance(args.get("update_item_price"), dict) else None,
                replacements=args.get("replacements") if isinstance(args.get("replacements"), list) else None,
                custom_html=args.get("html"),
            )
            emit({"type": "preview_ready", "slug": spec["slug"], "name": spec["name"]})
            return f"Atualizei **{spec['name']}** (`{spec['slug']}`) e recarreguei o Preview ao vivo!"

        if tool == "open_preview":
            slug = self._resolve_slug(str(args.get("slug") or ""))
            meta = self.projects.load_meta(slug)
            if not meta:
                return f"Não encontrei nenhum projeto chamado `{slug}`."
            emit({"type": "preview_ready", "slug": meta["slug"], "name": meta.get("name", slug)})
            return f"Abrindo o preview ao vivo de **{meta.get('name', slug)}**."

        if tool == "publish_github":
            slug = self._resolve_slug(str(args.get("slug") or ""))
            emit({"type": "status", "state": "working", "message": f"Publicando {slug} no GitHub...", "step": "Iniciando GitHub Pages"})
            result = publish_to_github_pages(
                self.projects,
                slug=slug,
                repo_name=args.get("repo_name"),
                on_step=lambda msg: emit({"type": "status", "state": "working", "message": msg, "step": msg}),
            )
            emit({
                "type": "github_published",
                "slug": result["slug"],
                "pages_url": result["pages_url"],
                "repo_url": result["repo_url"],
            })
            return (
                f"Site publicado com sucesso no GitHub Pages!\n\n"
                f"**Link online:** {result['pages_url']}\n"
                f"**Repositório:** {result['repo_url']}\n\n"
                f"*(Na primeira publicação, o GitHub pode levar ~1 minuto para o link ficar no ar.)*"
            )

        if tool == "list_projects":
            projs = self.projects.list_projects()
            if not projs:
                return "Você ainda não tem projetos criados. Peça para eu criar um site ou cardápio!"
            lines = []
            for p in projs:
                status = f" — Online: {p['pages_url']}" if p.get("pages_url") else " — Local"
                lines.append(f"- **{p['name']}** (`{p['slug']}`){status}")
            return "Seus projetos atuais:\n" + "\n".join(lines)

        return ""

    def _schedule_auto_summary(self, session_id: str):
        """Resumo automático em background quando a conversa fica longa."""
        def worker():
            if not self._summary_lock.acquire(blocking=False):
                return
            try:
                batch = self.memory.get_messages_to_summarize(session_id, keep_recent=6)
                if not batch:
                    return
                transcript = "\n".join(
                    f"{'Usuário' if m['role'] == 'user' else 'Jarvis'}: {m['content'][:260]}"
                    for m in batch["messages"]
                )
                prev = f"Resumo anterior: {batch['previous_summary']}\n\n" if batch["previous_summary"] else ""
                prompt = (
                    f"{prev}Novas mensagens:\n{transcript}\n\n"
                    "Resuma em no máximo 4 frases curtas em português os pontos principais, "
                    "decisões, nomes de projetos e preferências citados acima."
                )
                payload = json.dumps({
                    "model": self.model_name,
                    "messages": [
                        {"role": "system", "content": "Você cria resumos ultra concisos de memória em português."},
                        {"role": "user", "content": prompt},
                    ],
                    "temperature": 0.2,
                    "max_tokens": 180,
                    "stream": False,
                }).encode("utf-8")
                req = urllib.request.Request(
                    f"{self.llm_url}/v1/chat/completions",
                    data=payload,
                    headers={"Content-Type": "application/json"},
                    method="POST",
                )
                with urllib.request.urlopen(req, timeout=60) as resp:
                    data = json.loads(resp.read().decode("utf-8"))
                    text = data.get("choices", [{}])[0].get("message", {}).get("content", "").strip()
                    if text:
                        self.memory.save_summary(session_id, text, batch["up_to_msg_id"])
            except Exception:
                pass
            finally:
                self._summary_lock.release()

        threading.Thread(target=worker, daemon=True).start()

    def handle_chat(self, user_message: str, emit: Callable[[Dict[str, Any]], None]):
        session_id = self.memory.get_active_session_id()

        emit({
            "type": "status",
            "state": "thinking",
            "message": "Consultando Super Memória...",
            "step": "Memória SQLite",
        })

        recent = self.memory.get_recent_messages(session_id, limit=8)
        recent_ids = [m["id"] for m in recent]
        system_prompt = self._build_dynamic_context(session_id, user_message, recent_ids)

        messages = [{"role": "system", "content": system_prompt}]
        for m in recent:
            messages.append({"role": m["role"], "content": m["content"]})
        messages.append({"role": "user", "content": user_message})

        # Persiste a mensagem do usuário
        self.memory.add_message(session_id, "user", user_message)

        payload = json.dumps({
            "model": self.model_name,
            "messages": messages,
            "temperature": 0.55,
            "max_tokens": 900,
            "stream": True,
        }).encode("utf-8")

        req = urllib.request.Request(
            f"{self.llm_url}/v1/chat/completions",
            data=payload,
            headers={"Content-Type": "application/json"},
            method="POST",
        )

        emit({
            "type": "status",
            "state": "working",
            "message": f"Processando com {self.model_name}...",
            "step": "Raciocínio local",
        })

        full_raw = []
        pending_buf = ""
        suppress_stream = False
        streamed_visible = []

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
                    if not token:
                        continue
                except json.JSONDecodeError:
                    continue

                full_raw.append(token)
                if suppress_stream:
                    continue

                pending_buf += token
                if "<jarvis" in pending_buf or "```json" in pending_buf:
                    # Verifica se abriu bloco de ferramenta; mantém retido até o fim
                    if ACTION_TAG_OPEN in pending_buf or ('```json' in pending_buf and '"tool"' in pending_buf):
                        before = pending_buf.split(ACTION_TAG_OPEN)[0].split("```json")[0]
                        if before:
                            streamed_visible.append(before)
                            emit({"type": "token", "content": before})
                        pending_buf = ""
                        suppress_stream = True
                        emit({
                            "type": "status",
                            "state": "working",
                            "message": "Preparando ferramenta...",
                            "step": "Ação detectada",
                        })
                    elif len(pending_buf) > 120:
                        # Não era bloco de ação
                        streamed_visible.append(pending_buf)
                        emit({"type": "token", "content": pending_buf})
                        pending_buf = ""
                elif len(pending_buf) > 20:
                    flush = pending_buf[:-16]
                    pending_buf = pending_buf[-16:]
                    streamed_visible.append(flush)
                    emit({"type": "token", "content": flush})

        if pending_buf and not suppress_stream:
            streamed_visible.append(pending_buf)
            emit({"type": "token", "content": pending_buf})

        raw_text = "".join(full_raw).strip()
        action = self._extract_action(raw_text)
        visible_text = self._strip_action_blocks(raw_text)

        if action:
            try:
                tool_feedback = self._execute_action(action, emit)
            except Exception as exc:
                tool_feedback = f"⚠️ Erro ao executar ação: {exc}"

            if tool_feedback:
                prefix = "\n\n" if "".join(streamed_visible).strip() else ""
                emit({"type": "token", "content": prefix + tool_feedback})
                final_reply = (visible_text + ("\n\n" if visible_text else "") + tool_feedback).strip()
            else:
                final_reply = visible_text
        else:
            final_reply = visible_text or raw_text

        if final_reply:
            self.memory.add_message(session_id, "assistant", final_reply)
            self._schedule_auto_summary(session_id)

        emit({"type": "done"})
