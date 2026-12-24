#!/usr/bin/env python3
"""
J.A.R.V.I.S. Mobile - Coordenador Multi-Skill & Ferramentas (Fase 3 - Super Studio)
Fluxo inteligente desenhado para extrair o máximo do Qwen 2.5 3B:
- Seleciona automaticamente as Skills nas 4 camadas (Arquitetura, Nicho, Arte, Interatividade)
- Injeta apenas o catálogo enxuto relevante no contexto (sem estourar 4096 tokens)
- Suporta OCR de prints de cardápios/WhatsApp (incluindo múltiplos prints seguidos)
- Edição cirúrgica (por nome ou posição), Clonagem, Link Personalizado e GitHub Pages
"""

import json
import re
import sys
import threading
import urllib.error
import urllib.request
from pathlib import Path
from typing import Any, Callable, Dict, List, Optional

BASE_DIR = Path(__file__).resolve().parent.parent
if str(BASE_DIR) not in sys.path:
    sys.path.insert(0, str(BASE_DIR))

from github_publisher import publish_to_github_pages
from memory import MemoryStore
from projects import ProjectManager
from studio.skills.catalog import detect_skills_from_text, get_catalog_summary

ACTION_TAG_OPEN = "<jarvis_action>"
ACTION_TAG_CLOSE = "</jarvis_action>"

BASE_SYSTEM_PROMPT = """Você é o J.A.R.V.I.S., diretor de arte e assistente pessoal local rodando no celular Android.
Responda sempre em português do Brasil, de forma clara, objetiva e profissional.
Você opera o **Super Studio** (HTML/CSS/JS puros responsivos) com 4 camadas de Skills combináveis, Super Memória, leitor de prints (OCR) e publicação no GitHub Pages.

REGRAS DE OURO:
1. Para criar ou editar sites/cardápios, NUNCA escreva HTML cru no chat: use <jarvis_action>JSON</jarvis_action>.
2. Sempre preencha TEXTOS REAIS, criativos e persuasivos (nunca escreva "Lorem Ipsum" ou campos vazios).
3. Quando o usuário enviar texto de um print (OCR) ou briefing de WhatsApp, extraia TODOS os itens, categorias, preços e WhatsApp reais para montar o site/cardápio completo.
4. Para editar itens, você pode informar "index" (1 para 1º item, 2 para 2º...) OU "name".

FERRAMENTAS DISPONÍVEIS (use EXATAMENTE UM bloco <jarvis_action>JSON</jarvis_action> quando for agir):

1) Criar site, cardápio, catálogo, landing, portfólio, dashboard ou biolink:
<jarvis_action>{"tool":"create_studio_site","args":{"name":"Nome da Marca","architecture":"cardapio_delivery","niche":"hamburgueria","art_style":"food_vibrante","menu_layout":"lista_ifood","background_fx":"aurora","animation":"dinamica","sound_fx":false,"tagline":"Frase de impacto real","primary_color":"#f97316","mode":"dark","whatsapp":"11999999999","custom_link":"cardapio-brasa","items":[{"name":"Brasa Clássico","category":"Burgers","subcategory":"Artesanais","desc":"Descrição apetitosa","price":"R$ 32,90","tags":["Mais Pedido"]}]}}</jarvis_action>
Arquiteturas: cardapio_delivery, landing_vendas, institucional_servicos, catalogo_loja, portfolio_criativo, dashboard_analytics, biolink_pro.
Direções de arte: food_vibrante, luxo_editorial, cyber_futurista, minimal_apple, organico_natural, corporativo_premium, neon_dark, glass_moderno, barber_classic, pastel_doceria.
Backgrounds: aurora, mesh, grid_neon, particles, waves, dots, spotlight, grain, liquid_glass, clean.
Layouts cardápio: lista_ifood, grade_visual, carrossel_destaques, editorial_fino.
(Se for site/landing/serviços, envie "services" ou "plans" ou "gallery" com textos reais se o usuário pedir; o Studio completa o restante com qualidade de agência.)

2) Edição cirúrgica de projeto existente:
<jarvis_action>{"tool":"edit_studio_site","args":{"slug":"brasa-burger","primary_color":"#ef4444","background_fx":"aurora","menu_layout":"grade_visual","update_item":{"index":1,"price":"R$ 39,90"},"add_items":[{"name":"Brownie","category":"Sobremesas","desc":"Com sorvete","price":"R$ 16,00"}],"add_section":{"block":"faq_accordion","data":{"items":[{"q":"Entregam?","a":"Sim, em toda a cidade!"}]}}}}</jarvis_action>

3) Personalizar link do GitHub Pages e cartão de prévia do WhatsApp (SEO):
<jarvis_action>{"tool":"configure_link","args":{"slug":"brasa-burger","custom_link":"brasa-burger-oficial","seo_title":"Brasa Burger • Cardápio Digital","seo_description":"Peça os melhores smash burgers artesanais direto no WhatsApp!"}}</jarvis_action>

4) Clonar/adaptar um projeto para outro cliente:
<jarvis_action>{"tool":"clone_project","args":{"source_slug":"brasa-burger","new_name":"Pizzaria Bella Massa","primary_color":"#ef4444"}}</jarvis_action>

5) Publicar ou atualizar no GitHub Pages (usa o custom_link se definido):
<jarvis_action>{"tool":"publish_github","args":{"slug":"brasa-burger","repo_name":"brasa-burger-oficial"}}</jarvis_action>

6) Salvar na Super Memória permanente:
<jarvis_action>{"tool":"save_memory","args":{"key":"whatsapp","value":"11999999999"}}</jarvis_action>

7) Abrir preview / Listar projetos / Listar skills:
<jarvis_action>{"tool":"open_preview","args":{"slug":"brasa-burger"}}</jarvis_action>
<jarvis_action>{"tool":"list_projects","args":{}}</jarvis_action>
<jarvis_action>{"tool":"list_skills","args":{}}</jarvis_action>

Se for apenas conversa ou dúvida, responda normalmente SEM <jarvis_action>."""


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
        self._ocr_lock = threading.Lock()
        self._ocr_buffer: List[str] = []

    def push_ocr_text(self, text: str) -> int:
        with self._ocr_lock:
            self._ocr_buffer.append(text.strip())
            if len(self._ocr_buffer) > 8:
                self._ocr_buffer = self._ocr_buffer[-8:]
            return len(self._ocr_buffer)

    def clear_ocr_buffer(self):
        with self._ocr_lock:
            self._ocr_buffer.clear()

    def get_ocr_buffer_text(self) -> str:
        with self._ocr_lock:
            if not self._ocr_buffer:
                return ""
            parts = [f"--- PRINT {i+1} ---\n{txt}" for i, txt in enumerate(self._ocr_buffer)]
            return "\n\n".join(parts)

    def _build_dynamic_context(self, session_id: str, user_message: str, recent_ids: List[int]) -> str:
        sections = []

        # 1. Sugestão automática de Multi-Skill para o pedido atual
        suggested = detect_skills_from_text(user_message)
        sections.append(
            "SKILLS SUGERIDAS PARA ESTE PEDIDO:\n"
            f"- architecture='{suggested['architecture']}', niche='{suggested['niche']}', "
            f"art_style='{suggested['art_style']}', interactions={suggested['interactions']}"
        )

        # 2. Perfil permanente
        profile = self.memory.get_profile()
        if profile:
            lines = [f"- {p['key']}: {p['value']}" for p in profile[:10]]
            sections.append("MEMÓRIA DE PERFIL:\n" + "\n".join(lines))

        # 3. Resumo da conversa
        summary = self.memory.get_latest_summary(session_id)
        if summary and summary.get("summary"):
            sections.append("RESUMO ANTERIOR:\n" + summary["summary"])

        # 4. Lembranças relevantes da memória longa
        long_term = self.memory.search_long_term(user_message, exclude_ids=recent_ids, limit=2)
        if long_term:
            lt_lines = [f"- [{m['role']}]: {m['content'].replace(chr(10), ' ')[:150]}" for m in long_term]
            sections.append("LEMBRANÇAS RELEVANTES:\n" + "\n".join(lt_lines))

        # 5. Projetos existentes (com lista numerada dos primeiros itens do projeto mais recente para edição cirúrgica!)
        proj_list = self.projects.list_projects()
        if proj_list:
            p_lines = []
            for p in proj_list[:6]:
                gh_tag = f" | online: {p['pages_url']}" if p.get("pages_url") else " | local"
                p_lines.append(f"- slug='{p['slug']}' ({p['type']}): {p['name']} [link: {p['custom_link']}]{gh_tag}")
            sections.append("PROJETOS EXISTENTES:\n" + "\n".join(p_lines))

            # Detalhe rápido do projeto mais recente (itens numerados para o Qwen acertar edições!)
            latest_slug = next((p["slug"] for p in proj_list if p["slug"] != "demo-preview"), proj_list[0]["slug"])
            latest_meta = self.projects.load_meta(latest_slug) or {}
            items = latest_meta.get("items") or []
            if items:
                it_lines = [
                    f"  {i+1}. {it.get('name')} ({it.get('price', '')}) [{it.get('category', '')}]"
                    for i, it in enumerate(items[:12]) if isinstance(it, dict)
                ]
                sections.append(f"ITENS ATUAIS DE '{latest_slug}':\n" + "\n".join(it_lines))

        # 6. Buffer de Prints OCR (se o usuário mandou prints antes)
        ocr_text = self.get_ocr_buffer_text()
        if ocr_text:
            sections.append(
                "TEXTO EXTRAÍDO DE PRINTS ENVIADOS (OCR):\n"
                + ocr_text[:2000]
                + "\n(Use esses itens e preços reais se o usuário pedir para montar o cardápio/site!)"
            )

        return BASE_SYSTEM_PROMPT + "\n\n---\nCONTEXTO ATUAL:\n" + "\n\n".join(sections)

    def _extract_action(self, text: str) -> Optional[Dict[str, Any]]:
        match = re.search(r"<jarvis_action>\s*(\{[\s\S]*?\})\s*</jarvis_action>", text)
        if match:
            try:
                return json.loads(match.group(1))
            except json.JSONDecodeError:
                pass

        if ACTION_TAG_OPEN in text:
            after = text.split(ACTION_TAG_OPEN, 1)[1].strip()
            brace_match = re.search(r"(\{[\s\S]*\})", after)
            if brace_match:
                try:
                    return json.loads(brace_match.group(1))
                except json.JSONDecodeError:
                    pass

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
        for p in projects:
            if p["slug"] != "demo-preview":
                return p["slug"]
        return projects[0]["slug"]

    def _default_whatsapp(self) -> str:
        for fact in self.memory.get_profile():
            if any(k in fact["key"] for k in ("whats", "telefone", "celular", "fone")):
                return fact["value"]
        return ""

    def _execute_action(self, action: Dict[str, Any], user_message: str, emit: Callable[[Dict[str, Any]], None]) -> str:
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
            return f"Salvo na Super Memória permanente: **{key}** = `{value}`."

        if tool in ("create_studio_site", "create_site"):
            name = str(args.get("name") or "Novo Projeto").strip()
            if not args.get("whatsapp"):
                args["whatsapp"] = self._default_whatsapp()

            emit({"type": "status", "state": "working", "message": "Combinando Skills do Super Studio...", "step": "Multi-Skill 4 Camadas"})
            emit({"type": "status", "state": "working", "message": f"Montando {name} responsivo...", "step": "Compilando HTML/CSS/JS"})

            spec = self.projects.create_studio_site(args, prompt_hint=user_message)
            # Se havia buffer de OCR usado na criação, limpa para não misturar no próximo cliente
            if self._ocr_buffer and any(w in user_message.lower() for w in ("print", "imagem", "cardápio", "cardapio", "ocr", "esse", "isso")):
                self.clear_ocr_buffer()

            emit({"type": "preview_ready", "slug": spec["slug"], "name": spec["name"]})
            skills_used = ", ".join(spec.get("skills") or [])
            return (
                f"Pronto! Criei **{spec['name']}** (`{spec['slug']}`) usando o Super Studio e já abri o Preview ao vivo!\n"
                f"**Skills combinadas:** `{skills_used}`\n"
                f"No Preview você pode testar em **Celular / Tablet / PC**, personalizar o **Link & QR Code**, baixar o **ZIP** ou publicar no **GitHub Pages**."
            )

        if tool in ("edit_studio_site", "update_site"):
            slug = self._resolve_slug(str(args.get("slug") or ""))
            emit({"type": "status", "state": "working", "message": f"Aplicando edição cirúrgica em {slug}...", "step": "Recompilando Studio"})
            spec = self.projects.edit_studio_site(slug, args)
            emit({"type": "preview_ready", "slug": spec["slug"], "name": spec["name"]})
            return f"Atualizei **{spec['name']}** (`{spec['slug']}`) e recarreguei o Preview ao vivo!"

        if tool == "configure_link":
            slug = self._resolve_slug(str(args.get("slug") or ""))
            emit({"type": "status", "state": "working", "message": "Personalizando link e SEO...", "step": "Link & WhatsApp Card"})
            spec = self.projects.configure_link(
                slug=slug,
                custom_repo_name=args.get("custom_link") or args.get("repo_name"),
                seo_title=args.get("seo_title"),
                seo_description=args.get("seo_description"),
            )
            emit({"type": "preview_ready", "slug": spec["slug"], "name": spec["name"]})
            custom_name = (spec.get("link") or {}).get("repo_name") or slug
            return (
                f"Link e cartão de prévia atualizados para **{spec['name']}**!\n"
                f"- **Endereço personalizado:** `...github.io/{custom_name}/`\n"
                f"- **Título no WhatsApp:** {(spec.get('seo') or {}).get('title')}\n"
                f"Quando quiser colocar esse novo link no ar, peça para publicar ou toque em **Publicar** no Preview!"
            )

        if tool == "clone_project":
            src = self._resolve_slug(str(args.get("source_slug") or ""))
            new_name = str(args.get("new_name") or "Novo Cliente").strip()
            emit({"type": "status", "state": "working", "message": f"Clonando layout de {src}...", "step": f"Adaptando p/ {new_name}"})
            overrides = {k: v for k, v in args.items() if k not in ("source_slug", "new_name")}
            spec = self.projects.clone_project(src, new_name, overrides=overrides)
            emit({"type": "preview_ready", "slug": spec["slug"], "name": spec["name"]})
            return f"Clonei a estrutura de `{src}` para **{spec['name']}** (`{spec['slug']}`) e abri o Preview ao vivo!"

        if tool == "open_preview":
            slug = self._resolve_slug(str(args.get("slug") or ""))
            meta = self.projects.load_meta(slug)
            if not meta:
                return f"Não encontrei nenhum projeto chamado `{slug}`."
            emit({"type": "preview_ready", "slug": meta["slug"], "name": meta.get("name", slug)})
            return f"Abrindo o preview ao vivo de **{meta.get('name', slug)}**."

        if tool == "publish_github":
            slug = self._resolve_slug(str(args.get("slug") or ""))
            emit({"type": "status", "state": "working", "message": f"Publicando {slug} no GitHub Pages...", "step": "GitHub Pages"})
            result = publish_to_github_pages(
                self.projects,
                slug=slug,
                repo_name=args.get("repo_name") or args.get("custom_link"),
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
                f"Toque em **Link & QR** no Preview para gerar o QR Code pronto para impressão!"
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

        if tool == "list_skills":
            cat = get_catalog_summary()
            return (
                "**Super Studio — Catálogo Multi-Skill:**\n"
                f"- **Arquiteturas ({len(cat['architectures'])}):** {', '.join(cat['architectures'])}\n"
                f"- **Nichos ({len(cat['niches'])}):** {', '.join(cat['niches'])}\n"
                f"- **Direções de Arte ({len(cat['art_styles'])}):** {', '.join(cat['art_styles'])}\n"
                f"- **Backgrounds ({len(cat['backgrounds'])}):** {', '.join(cat['backgrounds'])}\n"
                f"- **Blocos disponíveis:** {len(cat['blocks'])} componentes responsivos."
            )

        return ""

    def _schedule_auto_summary(self, session_id: str):
        def worker():
            if not self._summary_lock.acquire(blocking=False):
                return
            try:
                batch = self.memory.get_messages_to_summarize(session_id, keep_recent=6)
                if not batch:
                    return
                transcript = "\n".join(
                    f"{'Usuário' if m['role'] == 'user' else 'Jarvis'}: {m['content'][:240]}"
                    for m in batch["messages"]
                )
                prev = f"Resumo anterior: {batch['previous_summary']}\n\n" if batch["previous_summary"] else ""
                prompt = (
                    f"{prev}Novas mensagens:\n{transcript}\n\n"
                    "Resuma em no máximo 4 frases curtas em português os pontos principais, "
                    "decisões, projetos e preferências citados acima."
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
            "message": "Consultando Super Memória & Skills...",
            "step": "Multi-Skill + SQLite",
        })

        recent = self.memory.get_recent_messages(session_id, limit=6)
        recent_ids = [m["id"] for m in recent]
        system_prompt = self._build_dynamic_context(session_id, user_message, recent_ids)

        messages = [{"role": "system", "content": system_prompt}]
        for m in recent:
            messages.append({"role": m["role"], "content": m["content"]})
        messages.append({"role": "user", "content": user_message})

        self.memory.add_message(session_id, "user", user_message)

        payload = json.dumps({
            "model": self.model_name,
            "messages": messages,
            "temperature": 0.5,
            "max_tokens": 1100,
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
            "step": "Direção de Arte IA",
        })

        full_raw = []
        pending_buf = ""
        suppress_stream = False
        streamed_visible = []

        with urllib.request.urlopen(req, timeout=220) as resp:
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
                            "message": "Acionando Super Studio...",
                            "step": "Ferramenta detectada",
                        })
                    elif len(pending_buf) > 120:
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
                tool_feedback = self._execute_action(action, user_message, emit)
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
