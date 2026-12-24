#!/usr/bin/env python3
"""
J.A.R.V.I.S. Mobile - Coordenador Turbo Multi-Skill, Propostas & Mini-CRM
Otimizado para Qwen 3.5 2B (Q4_K_M) em CPU ARM64:
  - Prompt base fixo enxuto (~190 tokens) p/ reutilização máxima de KV Cache (cache_prompt)
  - Injeção dinâmica de ferramentas sob demanda (envia só os 1-2 moldes necessários)
  - Fast-Path instantâneo (0s) para comandos diretos (desfazer, listar, abrir preview, CRM, publicar)
  - Auto-reparo de JSON + suporte a args achatados para 100% de confiabilidade em modelos 2B
  - Modo resposta direta (enable_thinking=False + filtro de stream <think>)
"""

import ast
import json
import re
import sys
import threading
import time
import unicodedata
import urllib.error
import urllib.request
from pathlib import Path
from typing import Any, Callable, Dict, List, Optional, Set, Tuple

BASE_DIR = Path(__file__).resolve().parent.parent
if str(BASE_DIR) not in sys.path:
    sys.path.insert(0, str(BASE_DIR))

from github_publisher import publish_to_github_pages
from memory import MemoryStore
from projects import ProjectManager
from studio.skills.catalog import detect_skills_from_text, get_catalog_summary

ACTION_TAG_OPEN = "<jarvis_action>"

# Prompt base 100% estático: garante reaproveitamento de KV Cache entre turnos no llama-server
BASE_SYSTEM_PROMPT = """Você é o J.A.R.V.I.S., diretor de arte, desenvolvedor web e sócio comercial local rodando no celular Android.
Responda sempre em português do Brasil, de forma clara, direta, criativa e profissional.
Você opera o Super Studio v2 (HTML/CSS/JS responsivos), Super Memória, Mini-CRM, leitor de prints (OCR) e GitHub Pages.

REGRAS DE OURO:
1. Para criar, editar, desfazer, clonar, publicar, configurar link, gerar proposta, salvar cliente ou memória, NUNCA escreva HTML cru no chat: escreva uma frase curta e emita EXATAMENTE UM bloco <jarvis_action>{"tool":"...","args":{...}}</jarvis_action> seguindo o molde do contexto.
2. Preencha sempre TEXTOS REAIS e persuasivos em PT-BR (nunca use "Lorem Ipsum" ou esqueleto vazio).
3. Se houver texto de print (OCR) no contexto, extraia TODOS os itens, categorias, preços e WhatsApp reais.
4. Para editar item de cardápio/catálogo, use "index" (1 = 1º item, 2 = 2º...) ou "name".
5. Se for apenas conversa ou dúvida, responda normalmente SEM <jarvis_action>."""

# Moldes compactos injetados sob demanda conforme a intenção do pedido
TOOL_SCHEMAS: Dict[str, str] = {
    "create_studio_site": (
        'Criar site/cardápio/catálogo/landing/portfólio/dashboard/biolink/convite:\n'
        '<jarvis_action>{"tool":"create_studio_site","args":{"name":"Nome","architecture":"cardapio_delivery","niche":"pizzaria","art_style":"food_vibrante","menu_layout":"lista_ifood","background_fx":"aurora","animation":"dinamica","sound_fx":false,"tagline":"Frase de impacto","primary_color":"#f97316","mode":"dark","whatsapp":"11999999999","custom_link":"meu-link","items":[{"name":"Item","category":"Categoria","subcategory":"Sub","desc":"Descrição apetitosa","price":"R$ 49,90","tags":["Mais Pedido"]}]}}</jarvis_action>\n'
        'Estilos: food_vibrante, luxo_editorial, cyber_futurista, minimal_apple, organico_natural, corporativo_premium, neon_dark, glass_moderno, barber_classic, pastel_doceria.\n'
        'Fundos: aurora, mesh, grid_neon, particles, waves, dots, spotlight, grain, liquid_glass, clean. '
        'Layouts cardápio: lista_ifood, grade_visual, carrossel_destaques, editorial_fino.'
    ),
    "edit_studio_site": (
        'Edição cirúrgica de projeto existente:\n'
        '<jarvis_action>{"tool":"edit_studio_site","args":{"slug":"slug-projeto","primary_color":"#ef4444","mode":"dark","background_fx":"aurora","menu_layout":"grade_visual","update_item":{"index":1,"price":"R$ 59,90"},"add_items":[{"name":"Novo Item","category":"Cat","desc":"Desc","price":"R$ 39,90"}],"add_section":{"block":"before_after","data":{"title":"Transformação"}}}}</jarvis_action>\n'
        'Blocos extras: before_after, countdown_offer, event_invite, faq_accordion, pricing_table, booking_whatsapp, testimonials, gallery_portfolio.'
    ),
    "undo_project": (
        'Desfazer última alteração do projeto:\n'
        '<jarvis_action>{"tool":"undo_project","args":{"slug":"slug-projeto"}}</jarvis_action>'
    ),
    "create_proposal": (
        'Gerar Proposta Comercial + cadastrar cliente no CRM + texto WhatsApp:\n'
        '<jarvis_action>{"tool":"create_proposal","args":{"client_name":"João","business":"Nome da Empresa","price":"R$ 297,00","recurring":"Pagamento único","deadline":"48 horas","project_slug":"slug-opcional","whatsapp":"11999999999"}}</jarvis_action>'
    ),
    "save_client": (
        'Cadastrar/atualizar cliente no Mini-CRM (status: lead, negotiating, closed, delivered):\n'
        '<jarvis_action>{"tool":"save_client","args":{"name":"João","business":"Empresa","whatsapp":"11999999999","project_slug":"slug","price":297,"recurring":50,"status":"closed","renewal_date":"2027-01-25","notes":"Obs"}}</jarvis_action>'
    ),
    "list_clients": (
        'Listar clientes e faturamento do CRM:\n'
        '<jarvis_action>{"tool":"list_clients","args":{}}</jarvis_action>'
    ),
    "configure_link": (
        'Personalizar link e cartão de prévia do WhatsApp:\n'
        '<jarvis_action>{"tool":"configure_link","args":{"slug":"slug-projeto","custom_link":"meu-link-curto","seo_title":"Marca • Cardápio","seo_description":"Peça online no WhatsApp!"}}</jarvis_action>'
    ),
    "clone_project": (
        'Clonar projeto existente para novo cliente:\n'
        '<jarvis_action>{"tool":"clone_project","args":{"source_slug":"slug-origem","new_name":"Nova Marca","primary_color":"#10b981"}}</jarvis_action>'
    ),
    "publish_github": (
        'Publicar projeto no GitHub Pages:\n'
        '<jarvis_action>{"tool":"publish_github","args":{"slug":"slug-projeto"}}</jarvis_action>'
    ),
    "save_memory": (
        'Salvar fato permanente na Super Memória:\n'
        '<jarvis_action>{"tool":"save_memory","args":{"key":"whatsapp","value":"11999999999"}}</jarvis_action>'
    ),
    "open_preview": (
        'Abrir preview de um projeto:\n'
        '<jarvis_action>{"tool":"open_preview","args":{"slug":"slug-projeto"}}</jarvis_action>'
    ),
    "list_projects": (
        'Listar projetos criados:\n'
        '<jarvis_action>{"tool":"list_projects","args":{}}</jarvis_action>'
    ),
    "list_skills": (
        'Listar skills e modelos do Super Studio:\n'
        '<jarvis_action>{"tool":"list_skills","args":{}}</jarvis_action>'
    ),
}


def _strip_accents(text: str) -> str:
    nfkd = unicodedata.normalize("NFKD", text or "")
    return "".join(ch for ch in nfkd if not unicodedata.combining(ch))


def _norm_cmd(text: str) -> str:
    clean = _strip_accents(text).lower()
    clean = re.sub(r"[^\w\s]", " ", clean)
    return re.sub(r"\s+", " ", clean).strip()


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

    # ---- Roteador Instantâneo (0 segundo) para comandos diretos ----

    def _try_fast_path(self, user_message: str) -> Optional[Dict[str, Any]]:
        """Detecta comandos diretos e inequívocos que não precisam esperar o LLM."""
        cmd = _norm_cmd(user_message)
        if not cmd or len(cmd) > 65:
            return None

        # Desfazer última alteração
        if re.match(
            r"^(?:jarvis\s+)?(?:desfaz|desfazer|desfaca|volta(?:r)?\s+(?:a\s+)?versao(?:\s+anterior)?|volta\s+como\s+estava)$",
            cmd,
        ):
            return {"tool": "undo_project", "args": {}}

        # Listar projetos
        if re.match(
            r"^(?:jarvis\s+)?(?:(?:mostra|mostrar|lista|listar|ver|quais(?:\s+sao)?)\s+)?(?:os\s+|meus\s+)?projetos(?:\s+criados|\s+atuais)?$",
            cmd,
        ):
            return {"tool": "list_projects", "args": {}}

        # Listar clientes / CRM
        if re.match(
            r"^(?:jarvis\s+)?(?:(?:mostra|mostrar|lista|listar|ver|abre|abrir|quais(?:\s+sao)?)\s+)?(?:(?:os\s+|meus\s+)?clientes|crm|mini\s*crm|(?:meu\s+)?faturamento)$",
            cmd,
        ):
            return {"tool": "list_clients", "args": {}}

        # Abrir preview atual
        if re.match(
            r"^(?:jarvis\s+)?(?:abre|abrir|mostra|mostrar|ver)\s+(?:o\s+)?(?:preview|site|projeto|cardapio)(?:\s+atual|\s+ultimo)?$",
            cmd,
        ):
            return {"tool": "open_preview", "args": {}}

        # Publicar projeto atual no GitHub Pages
        if re.match(
            r"^(?:jarvis\s+)?(?:publica|publicar|publique|coloca|colocar|sobe|subir)\s+(?:(?:o\s+|esse\s+|este\s+)?(?:site|projeto|cardapio|ultimo|atual)\s+)?(?:no\s+github(?:\s+pages)?|no\s+ar|online)$",
            cmd,
        ):
            return {"tool": "publish_github", "args": {}}

        # Listar skills do Super Studio
        if re.match(
            r"^(?:jarvis\s+)?(?:(?:mostra|mostrar|lista|listar|quais(?:\s+sao)?)\s+)?(?:as\s+|suas\s+)?skills(?:\s+do\s+studio)?$",
            cmd,
        ):
            return {"tool": "list_skills", "args": {}}

        return None

    # ---- Detecção de Intenções para Injeção Dinâmica de Ferramentas ----

    def _detect_intents(self, user_message: str, has_ocr: bool, has_projects: bool) -> List[str]:
        norm = _norm_cmd(user_message)
        intents: List[str] = []

        def add(tool_name: str):
            if tool_name not in intents:
                intents.append(tool_name)

        def has_any(words: Tuple[str, ...]) -> bool:
            for w in words:
                if len(w) <= 3:
                    if re.search(rf"\b{re.escape(w)}\b", norm):
                        return True
                elif w in norm:
                    return True
            return False

        # 1. Proposta comercial
        if has_any(("proposta", "orcamento", "apresentacao comercial", "fechar cliente")):
            add("create_proposal")

        # 2. CRM / Clientes
        if has_any(("cliente", "clientes", "crm", "faturamento", "mensalidade", "renovacao", "negociacao", "lead", "fechado", "entregue", "cadastra")):
            if has_any(("lista", "mostra", "ver", "quais", "faturamento", "resumo")):
                add("list_clients")
            add("save_client")

        # 3. Clonar projeto
        if has_any(("clona", "clonar", "clone", "duplica", "duplicar", "copia", "copiar", "baseado no", "igual ao", "parecido com")):
            add("clone_project")

        # 4. Criar site / cardápio / convite / catálogo / landing / OCR
        if has_ocr or has_any((
            "cria", "criar", "crie", "monta", "montar", "monte", "gera", "gerar", "gere",
            "faca", "faz um", "faz uma", "fazer um", "fazer uma",
            "cardapio", "landing", "portfolio", "catalogo", "convite", "biolink", "link na bio",
            "dashboard", "hamburgueria", "pizzaria", "acai", "sushi", "barbearia", "clinica",
            "academia", "estetica", "pet shop", "oficina", "imobiliaria", "advocacia", "doceria",
            "cafeteria", "loja", "site novo", "novo site", "nova pagina", "print", "ocr",
        )):
            # Se pediu especificamente só proposta sem pedir site, evita poluir
            if "create_proposal" not in intents or has_any(("site", "cardapio", "landing", "convite", "catalogo", "print")):
                add("create_studio_site")

        # 5. Edição cirúrgica de projeto existente
        if has_projects and has_any((
            "muda", "mudar", "mude", "altera", "alterar", "altere", "troca", "trocar", "troque",
            "edita", "editar", "edite", "atualiza", "atualizar", "adiciona", "adicionar", "adicione",
            "coloca", "colocar", "coloque", "remove", "remover", "tira", "tirar", "deixa", "deixar",
            "aumenta", "diminui", "corrige", "corrigir", "cor", "preco", "valor", "fundo",
            "layout", "modo claro", "modo escuro", "dark", "light", "antes e depois", "contador",
            "cupom", "borda", "meio a meio", "primeiro", "segundo", "terceiro", "ultimo", "item",
            "secao", "bloco", "tagline", "slogan", "titulo", "whatsapp",
        )):
            add("edit_studio_site")

        # 6. Desfazer
        if has_projects and has_any(("desfaz", "desfazer", "desfaca", "versao anterior", "reverte", "reverter")):
            add("undo_project")

        # 7. Link personalizado / QR / prévia WhatsApp
        if has_projects and has_any(("link", "url", "dominio", "slug", "previa", "seo", "qr")):
            add("configure_link")

        # 8. Publicar no GitHub Pages
        if has_any(("publica", "publicar", "publique", "github", "pages", "colocar no ar", "coloca no ar", "subir", "sobe")):
            add("publish_github")

        # 9. Salvar na Super Memória
        if has_any((
            "lembra", "lembrar", "lembre", "guarda", "salva na memoria", "anota",
            "meu nome", "meu whatsapp", "meu telefone", "minha marca", "minha agencia", "meu pix",
        )):
            add("save_memory")

        # 10. Abrir preview / listar projetos / listar skills
        if has_any(("preview", "abre o", "abrir o", "mostra o")):
            add("open_preview")
        if has_any(("projetos", "meus sites")):
            add("list_projects")
        if has_any(("skills", "quais modelos", "quais blocos", "catalogo do studio")):
            add("list_skills")

        return intents[:4]

    def _build_turn_context(
        self,
        session_id: str,
        user_message: str,
        recent_ids: List[int],
        intents: List[str],
        proj_list: List[Dict[str, Any]],
        ocr_text: str,
    ) -> str:
        """Monta contexto enxuto por turno (injetado só na mensagem atual p/ manter KV cache intacto)."""
        sections: List[str] = []
        intent_set: Set[str] = set(intents)

        # 1. Perfil permanente (curto, 1 linha)
        profile = self.memory.get_profile()
        if profile:
            facts = "; ".join(f"{p['key']}={p['value']}" for p in profile[:8])
            sections.append(f"PERFIL: {facts}")

        # 2. Resumo anterior da sessão
        summary = self.memory.get_latest_summary(session_id)
        if summary and summary.get("summary"):
            sections.append("RESUMO: " + summary["summary"][:360])

        # 3. Memória longa (só quando não for criação/edição óbvia com OCR)
        if not ocr_text:
            long_term = self.memory.search_long_term(user_message, exclude_ids=recent_ids, limit=2)
            if long_term:
                lt = " | ".join(f"[{m['role']}]: {m['content'].replace(chr(10), ' ')[:110]}" for m in long_term)
                sections.append("MEMÓRIA LONGA: " + lt)

        # 4. Skills sugeridas (apenas quando criar ou clonar site)
        if "create_studio_site" in intent_set:
            suggested = detect_skills_from_text(user_message)
            sections.append(
                f"SKILLS SUGERIDAS: architecture='{suggested['architecture']}', "
                f"niche='{suggested['niche']}', art_style='{suggested['art_style']}', "
                f"interactions={suggested['interactions']}"
            )

        # 5. Projetos existentes (apenas quando a intenção envolve projetos)
        proj_intents = {
            "edit_studio_site", "undo_project", "configure_link", "clone_project",
            "publish_github", "open_preview", "list_projects", "create_proposal", "save_client",
        }
        if proj_list and (intent_set & proj_intents):
            p_lines = []
            for p in proj_list[:5]:
                gh_tag = " [online]" if p.get("pages_url") else " [local]"
                p_lines.append(f"- slug='{p['slug']}': {p['name']} ({p['type']}){gh_tag}")
            sections.append("PROJETOS:\n" + "\n".join(p_lines))

            # Lista numerada de itens APENAS para edição cirúrgica
            if "edit_studio_site" in intent_set:
                latest_slug = next((p["slug"] for p in proj_list if p["slug"] != "demo-preview"), proj_list[0]["slug"])
                latest_meta = self.projects.load_meta(latest_slug) or {}
                items = latest_meta.get("items") or []
                if items:
                    it_lines = [
                        f"  {i+1}. {it.get('name')} ({it.get('price', '')}) [{it.get('category', '')}]"
                        for i, it in enumerate(items[:12]) if isinstance(it, dict)
                    ]
                    sections.append(f"ITENS DE '{latest_slug}':\n" + "\n".join(it_lines))

        # 6. Mini-CRM (apenas quando o pedido envolver CRM ou proposta)
        if intent_set & {"save_client", "list_clients", "create_proposal"}:
            clients = self.memory.list_clients()
            if clients:
                c_lines = [
                    f"- {c['name']} ({c['business']}) R${c['price']:.0f} [{c['status']}]"
                    for c in clients[:6]
                ]
                sections.append("CLIENTES CRM:\n" + "\n".join(c_lines))

        # 7. Buffer de Prints OCR (sempre que houver prints pendentes)
        if ocr_text:
            sections.append(
                "TEXTO EXTRAÍDO DE PRINTS (OCR):\n"
                + ocr_text[:2200]
                + "\n(Extraia TODOS os itens, categorias e preços reais acima!)"
            )

        # 8. Injeção Dinâmica de Ferramentas (somente as relevantes!)
        if intents:
            schema_blocks = [TOOL_SCHEMAS[t] for t in intents if t in TOOL_SCHEMAS]
            if schema_blocks:
                sections.append("FERRAMENTA(S) PARA ESTE PEDIDO:\n" + "\n\n".join(schema_blocks))

        return "\n\n".join(sections)

    # ---- Limpeza de <think> + Extração e Auto-Reparo de JSON ----

    def _strip_think_tags(self, text: str) -> str:
        """Remove qualquer tag interna <think>...</think> que o Qwen possa emitir."""
        cleaned = re.sub(r"<think>[\s\S]*?(?:</think>|$)", "", text, flags=re.IGNORECASE)
        return cleaned.strip()

    def _parse_json_lenient(self, raw: str) -> Optional[Dict[str, Any]]:
        """Tenta fazer parse de JSON com auto-reparo para pequenos desvios de modelos 2B."""
        if not raw:
            return None
        candidate = raw.strip()

        # Tentativa 1: JSON válido direto
        try:
            obj = json.loads(candidate)
            if isinstance(obj, dict) and obj.get("tool"):
                return self._normalize_action_dict(obj)
        except json.JSONDecodeError:
            pass

        # Normalizações comuns: aspas tipográficas, comentários, quebras cruas e vírgulas sobrando
        repaired = (
            candidate.replace("\u201c", '"')
            .replace("\u201d", '"')
            .replace("\u2018", "'")
            .replace("\u2019", "'")
        )
        repaired = re.sub(r"//[^\n]*", "", repaired)
        repaired = re.sub(r",\s*([}\]])", r"\1", repaired)
        repaired = re.sub(r"[\r\n\t]+", " ", repaired)

        # Equilibra colchetes/chaves não fechados (caso cortado perto do max_tokens)
        repaired = self._balance_json_delimiters(repaired)

        try:
            obj = json.loads(repaired)
            if isinstance(obj, dict) and obj.get("tool"):
                return self._normalize_action_dict(obj)
        except json.JSONDecodeError:
            pass

        # Fallback: dict estilo Python com aspas simples
        try:
            py_like = re.sub(r"\btrue\b", "True", repaired)
            py_like = re.sub(r"\bfalse\b", "False", py_like)
            py_like = re.sub(r"\bnull\b", "None", py_like)
            obj = ast.literal_eval(py_like)
            if isinstance(obj, dict) and obj.get("tool"):
                return self._normalize_action_dict(obj)
        except Exception:
            pass

        return None

    def _balance_json_delimiters(self, text: str) -> str:
        stack: List[str] = []
        in_str = False
        esc = False
        for ch in text:
            if esc:
                esc = False
                continue
            if ch == "\\" and in_str:
                esc = True
                continue
            if ch == '"':
                in_str = not in_str
                continue
            if in_str:
                continue
            if ch in "{[":
                stack.append("}" if ch == "{" else "]")
            elif ch in "}]" and stack and stack[-1] == ch:
                stack.pop()
        out = text
        if in_str:
            out += '"'
        if stack:
            out = re.sub(r",\s*$", "", out)
            out += "".join(reversed(stack))
        return out

    def _normalize_action_dict(self, obj: Dict[str, Any]) -> Dict[str, Any]:
        """Garante formato {'tool': str, 'args': dict} mesmo se o modelo achatar as chaves."""
        tool = str(obj.get("tool") or "").strip()
        args = obj.get("args")
        if not isinstance(args, dict):
            args = {k: v for k, v in obj.items() if k != "tool"}
        return {"tool": tool, "args": args}

    def _extract_balanced_object(self, text: str, start_idx: int) -> Optional[str]:
        depth = 0
        in_str = False
        esc = False
        for i in range(start_idx, len(text)):
            ch = text[i]
            if esc:
                esc = False
                continue
            if ch == "\\" and in_str:
                esc = True
                continue
            if ch == '"':
                in_str = not in_str
                continue
            if in_str:
                continue
            if ch == "{":
                depth += 1
            elif ch == "}":
                depth -= 1
                if depth == 0:
                    return text[start_idx : i + 1]
        return text[start_idx:]

    def _extract_action(self, text: str) -> Optional[Dict[str, Any]]:
        clean = self._strip_think_tags(text)

        # 1. Tag padrão <jarvis_action>...</jarvis_action> (mesmo se faltar '}' no fim)
        match = re.search(r"<jarvis_action>([\s\S]*?)</jarvis_action>", clean)
        if match:
            inner = match.group(1).strip()
            brace_pos = inner.find("{")
            if brace_pos != -1:
                parsed = self._parse_json_lenient(inner[brace_pos:])
                if parsed:
                    return parsed

        # 2. Tag aberta sem fechamento
        if ACTION_TAG_OPEN in clean:
            after = clean.split(ACTION_TAG_OPEN, 1)[1].split("</jarvis_action>", 1)[0].strip()
            brace_pos = after.find("{")
            if brace_pos != -1:
                parsed = self._parse_json_lenient(self._extract_balanced_object(after, brace_pos) or "")
                if parsed:
                    return parsed

        # 3. Bloco markdown ```json {...} ```
        code_match = re.search(r"```(?:json)?\s*(\{[\s\S]*?\"tool\"[\s\S]*?\})\s*```", clean)
        if code_match:
            parsed = self._parse_json_lenient(code_match.group(1))
            if parsed:
                return parsed

        # 4. Fallback: objeto JSON nu contendo "tool"
        bare_match = re.search(r"\{\s*[\"']tool[\"']\s*:", clean)
        if bare_match:
            raw_obj = self._extract_balanced_object(clean, bare_match.start())
            parsed = self._parse_json_lenient(raw_obj or "")
            if parsed:
                return parsed

        return None

    def _strip_action_blocks(self, text: str) -> str:
        cleaned = self._strip_think_tags(text)
        cleaned = re.sub(r"<jarvis_action>[\s\S]*?(?:</jarvis_action>|$)", "", cleaned)
        cleaned = re.sub(r"```(?:json)?\s*\{[\s\S]*?[\"']tool[\"'][\s\S]*?\}\s*```", "", cleaned)
        bare_match = re.search(r"\{\s*[\"']tool[\"']\s*:", cleaned)
        if bare_match:
            raw_obj = self._extract_balanced_object(cleaned, bare_match.start())
            if raw_obj:
                cleaned = cleaned.replace(raw_obj, "")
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

    # ---- Execução de Ferramentas ----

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

            emit({"type": "status", "state": "working", "message": "Combinando Skills do Super Studio v2...", "step": "Multi-Skill 4 Camadas"})
            emit({"type": "status", "state": "working", "message": f"Montando {name} responsivo...", "step": "Compilando HTML/CSS/JS"})

            spec = self.projects.create_studio_site(args, prompt_hint=user_message)
            if self._ocr_buffer and any(w in _norm_cmd(user_message) for w in ("print", "imagem", "cardapio", "ocr", "esse", "isso", "monta")):
                self.clear_ocr_buffer()

            emit({"type": "preview_ready", "slug": spec["slug"], "name": spec["name"]})
            skills_used = ", ".join(spec.get("skills") or [])
            return (
                f"Pronto! Criei **{spec['name']}** (`{spec['slug']}`) no Super Studio v2 e já abri o Preview ao vivo!\n"
                f"**Skills combinadas:** `{skills_used}`\n"
                f"No Preview você pode adicionar **Fotos & Logo**, **Desfazer** alterações, personalizar **Link & QR** ou **Publicar** no ar."
            )

        if tool in ("edit_studio_site", "update_site"):
            slug = self._resolve_slug(str(args.get("slug") or ""))
            emit({"type": "status", "state": "working", "message": f"Aplicando edição cirúrgica em {slug}...", "step": "Snapshot + Recompilar"})
            spec = self.projects.edit_studio_site(slug, args)
            emit({"type": "preview_ready", "slug": spec["slug"], "name": spec["name"]})
            return f"Atualizei **{spec['name']}** (`{spec['slug']}`) e recarreguei o Preview! *(Se quiser voltar como estava, é só dizer 'desfaz' ou tocar em Desfazer.)*"

        if tool == "undo_project":
            slug = self._resolve_slug(str(args.get("slug") or ""))
            emit({"type": "status", "state": "working", "message": f"Restaurando versão anterior de {slug}...", "step": "Desfazer versão"})
            spec = self.projects.undo_project(slug)
            emit({"type": "preview_ready", "slug": spec["slug"], "name": spec["name"]})
            return f"Pronto! Voltei **{spec['name']}** (`{spec['slug']}`) para a versão anterior e recarreguei o Preview."

        if tool == "create_proposal":
            client_name = str(args.get("client_name") or args.get("business") or "Cliente").strip()
            business = str(args.get("business") or client_name).strip()
            price = str(args.get("price") or "R$ 297,00").strip()
            recurring = str(args.get("recurring") or "Pagamento único • Sem mensalidade obrigatória").strip()
            deadline = str(args.get("deadline") or "Entrega em até 48 horas").strip()
            ref_slug = self._resolve_slug(str(args.get("project_slug") or "")) if args.get("project_slug") else ""
            demo_url = str(args.get("demo_url") or "")
            if not demo_url and ref_slug:
                ref_meta = self.projects.load_meta(ref_slug) or {}
                demo_url = (ref_meta.get("github") or {}).get("pages_url") or ""

            emit({"type": "status", "state": "working", "message": f"Gerando proposta para {business}...", "step": "Proposta + CRM"})
            prop_args = {
                "name": f"Proposta {business}",
                "architecture": "proposta_comercial",
                "art_style": "luxo_editorial",
                "client_name": business,
                "price": price,
                "recurring": recurring,
                "deadline": deadline,
                "demo_url": demo_url,
                "whatsapp": self._default_whatsapp() or str(args.get("whatsapp") or ""),
                "tagline": f"Proposta exclusiva preparada para {business} vender mais pelo WhatsApp.",
                "deliverables": args.get("deliverables"),
            }
            spec = self.projects.create_studio_site(prop_args, prompt_hint=f"proposta {business}")

            self.memory.upsert_client(
                name=client_name,
                business=business,
                whatsapp=str(args.get("whatsapp") or ""),
                project_slug=ref_slug or spec["slug"],
                site_url=demo_url,
                price=price,
                status="negotiating",
                notes=f"Proposta gerada ({spec['slug']}) - {price}",
            )
            emit({"type": "preview_ready", "slug": spec["slug"], "name": spec["name"]})

            wa_msg = (
                f"Olá {client_name}! Tudo bem? Preparei um modelo exclusivo para a *{business}* "
                f"pra você ver como fica profissional no celular dos clientes."
                + (f"\n\nVeja o protótipo pronto aqui: {demo_url}" if demo_url else "")
                + f"\n\nO investimento fica em apenas *{price}* ({deadline}). Posso já deixar tudo no ar pra você hoje?"
            )
            return (
                f"Criei a página de proposta **`{spec['slug']}`**, cadastrei **{business}** no seu Mini-CRM (*Em negociação*) e abri o Preview!\n\n"
                f"**Mensagem pronta pra copiar e mandar no WhatsApp do cliente:**\n"
                f"```\n{wa_msg}\n```"
            )

        if tool == "save_client":
            name = str(args.get("name") or args.get("business") or "Cliente").strip()
            emit({"type": "status", "state": "working", "message": "Atualizando Mini-CRM...", "step": f"CRM: {name}"})
            ref_slug = self._resolve_slug(str(args.get("project_slug") or "")) if args.get("project_slug") else ""
            site_url = str(args.get("site_url") or "")
            if not site_url and ref_slug:
                ref_meta = self.projects.load_meta(ref_slug) or {}
                site_url = (ref_meta.get("github") or {}).get("pages_url") or ""
            saved = self.memory.upsert_client(
                name=name,
                business=str(args.get("business") or ""),
                whatsapp=str(args.get("whatsapp") or ""),
                project_slug=ref_slug,
                site_url=site_url,
                price=args.get("price", 0),
                recurring=args.get("recurring", 0),
                status=str(args.get("status") or "negotiating"),
                renewal_date=str(args.get("renewal_date") or ""),
                notes=str(args.get("notes") or ""),
            )
            emit({"type": "memory_updated"})
            return (
                f"Cliente salvo no seu Mini-CRM: **{saved['name']}** ({saved['business'] or '—'}) • "
                f"Valor: **R$ {saved['price']:.2f}** • Status: `{saved['status']}`."
            )

        if tool == "list_clients":
            clients = self.memory.list_clients(status=args.get("status"))
            summary = self.memory.get_crm_summary()
            if not clients:
                return "Seu Mini-CRM ainda não tem clientes cadastrados. Você pode cadastrar pelo chat ou no ícone do Cérebro → aba Clientes."
            status_pt = {"lead": "Lead", "negotiating": "Em negociação", "closed": "Fechado", "delivered": "Entregue"}
            lines = [
                f"**Resumo CRM:** Fechado: **R$ {summary['closed_total']:.2f}** | Em negociação: **R$ {summary['negotiating_total']:.2f}** | Mensalidades: **R$ {summary['mrr_total']:.2f}/mês**\n"
            ]
            for c in clients:
                st = status_pt.get(c["status"], c["status"])
                ren = f" | Renovação: {c['renewal_date']}" if c.get("renewal_date") else ""
                lines.append(f"- **{c['name']}** ({c['business'] or '—'}) — R$ {c['price']:.2f} [{st}]{ren}")
            return "\n".join(lines)

        if tool == "configure_link":
            slug = self._resolve_slug(str(args.get("slug") or ""))
            emit({"type": "status", "state": "working", "message": "Personalizando link e prévia...", "step": "Link & WhatsApp Card"})
            spec = self.projects.configure_link(
                slug=slug,
                custom_repo_name=args.get("custom_link") or args.get("repo_name"),
                seo_title=args.get("seo_title"),
                seo_description=args.get("seo_description"),
            )
            emit({"type": "preview_ready", "slug": spec["slug"], "name": spec["name"]})
            custom_name = (spec.get("link") or {}).get("repo_name") or slug
            return f"Link personalizado atualizado para **{spec['name']}** (`...github.io/{custom_name}/`)."

        if tool == "clone_project":
            src = self._resolve_slug(str(args.get("source_slug") or ""))
            new_name = str(args.get("new_name") or "Novo Cliente").strip()
            emit({"type": "status", "state": "working", "message": f"Clonando layout de {src}...", "step": f"Adaptando p/ {new_name}"})
            overrides = {k: v for k, v in args.items() if k not in ("source_slug", "new_name")}
            spec = self.projects.clone_project(src, new_name, overrides=overrides)
            emit({"type": "preview_ready", "slug": spec["slug"], "name": spec["name"]})
            return f"Clonei a estrutura de `{src}` para **{spec['name']}** (`{spec['slug']}`) e abri o Preview!"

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
                f"Toque em **Link & QR** no Preview para copiar o link ou baixar o QR Code!"
            )

        if tool == "list_projects":
            projs = self.projects.list_projects()
            if not projs:
                return "Você ainda não tem projetos criados. Peça para eu criar um site, cardápio ou convite!"
            lines = []
            for p in projs:
                status = f" — Online: {p['pages_url']}" if p.get("pages_url") else " — Local"
                lines.append(f"- **{p['name']}** (`{p['slug']}`){status}")
            return "Seus projetos atuais:\n" + "\n".join(lines)

        if tool == "list_skills":
            cat = get_catalog_summary()
            return (
                "**Super Studio v2 — Catálogo Multi-Skill:**\n"
                f"- **Arquiteturas ({len(cat['architectures'])}):** {', '.join(cat['architectures'])}\n"
                f"- **Nichos ({len(cat['niches'])}):** {', '.join(cat['niches'])}\n"
                f"- **Direções de Arte ({len(cat['art_styles'])}):** {', '.join(cat['art_styles'])}\n"
                f"- **Blocos disponíveis:** {len(cat['blocks'])} componentes responsivos."
            )

        return ""

    # ---- Auto-resumo econômico em segundo plano ----

    def _schedule_auto_summary(self, session_id: str):
        def worker():
            if not self._summary_lock.acquire(blocking=False):
                return
            try:
                batch = self.memory.get_messages_to_summarize(session_id, keep_recent=6, min_batch=10)
                if not batch:
                    return
                time.sleep(2.5)
                transcript = "\n".join(
                    f"{'Usuário' if m['role'] == 'user' else 'Jarvis'}: {m['content'][:200]}"
                    for m in batch["messages"]
                )
                prev = f"Resumo anterior: {batch['previous_summary']}\n\n" if batch["previous_summary"] else ""
                prompt = (
                    f"{prev}Novas mensagens:\n{transcript}\n\n"
                    "Resuma em no máximo 3 frases curtas em português os pontos principais, "
                    "clientes, projetos e preferências citados acima."
                )
                payload = json.dumps({
                    "model": self.model_name,
                    "messages": [
                        {"role": "system", "content": "Você cria resumos ultra concisos de memória em português."},
                        {"role": "user", "content": prompt},
                    ],
                    "chat_template_kwargs": {"enable_thinking": False},
                    "cache_prompt": False,
                    "temperature": 0.2,
                    "max_tokens": 140,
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
                    text = self._strip_think_tags(
                        data.get("choices", [{}])[0].get("message", {}).get("content", "")
                    )
                    if text:
                        self.memory.save_summary(session_id, text, batch["up_to_msg_id"])
            except Exception:
                pass
            finally:
                self._summary_lock.release()

        threading.Thread(target=worker, daemon=True).start()

    # ---- Fluxo Principal do Chat ----

    def handle_chat(self, user_message: str, emit: Callable[[Dict[str, Any]], None]):
        session_id = self.memory.get_active_session_id()

        # 1. Fast-Path Instantâneo (0s) para comandos diretos sem precisar chamar o LLM
        fast_action = self._try_fast_path(user_message)
        if fast_action:
            self.memory.add_message(session_id, "user", user_message)
            emit({
                "type": "status",
                "state": "working",
                "message": "Atalho instantâneo ativado...",
                "step": "Modo Turbo 0s",
            })
            try:
                reply = self._execute_action(fast_action, user_message, emit)
            except Exception as exc:
                reply = f"⚠️ Não consegui executar: {exc}"
            if reply:
                emit({"type": "token", "content": reply})
                self.memory.add_message(session_id, "assistant", reply)
            emit({"type": "done"})
            return

        # 2. Prepara contexto dinâmico enxuto mantendo prefixo do KV cache 100% fixo
        emit({
            "type": "status",
            "state": "thinking",
            "message": "Analisando pedido e selecionando skills...",
            "step": "Turbo Multi-Skill",
        })

        recent = self.memory.get_recent_messages(session_id, limit=4)
        recent_ids = [m["id"] for m in recent]
        proj_list = self.projects.list_projects()
        ocr_text = self.get_ocr_buffer_text()
        intents = self._detect_intents(user_message, has_ocr=bool(ocr_text), has_projects=bool(proj_list))
        turn_context = self._build_turn_context(session_id, user_message, recent_ids, intents, proj_list, ocr_text)

        messages: List[Dict[str, str]] = [{"role": "system", "content": BASE_SYSTEM_PROMPT}]
        for m in recent:
            messages.append({"role": m["role"], "content": m["content"]})

        if turn_context:
            final_user_content = f"[CONTEXTO DO TURNO]\n{turn_context}\n[/CONTEXTO DO TURNO]\n\nPEDIDO DO USUÁRIO: {user_message}"
        else:
            final_user_content = user_message
        messages.append({"role": "user", "content": final_user_content})

        self.memory.add_message(session_id, "user", user_message)

        # Parâmetros adaptativos: velocidade máxima em conversa, folga p/ JSON completo na criação
        if ocr_text or "create_studio_site" in intents:
            max_tokens = 1050
            temperature = 0.35
        elif intents:
            max_tokens = 650
            temperature = 0.35
        else:
            max_tokens = 450
            temperature = 0.6

        payload = json.dumps({
            "model": self.model_name,
            "messages": messages,
            "chat_template_kwargs": {"enable_thinking": False},
            "cache_prompt": True,
            "temperature": temperature,
            "max_tokens": max_tokens,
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
            "step": f"{self.model_name} Turbo",
        })

        full_raw: List[str] = []
        pending_buf = ""
        suppress_stream = False
        in_think_block = False
        streamed_visible: List[str] = []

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

                # Filtra eventual bloco <think>...</think> em tempo real
                if in_think_block:
                    if "</think>" in pending_buf:
                        pending_buf = pending_buf.split("</think>", 1)[1].lstrip()
                        in_think_block = False
                    else:
                        if len(pending_buf) > 40:
                            pending_buf = pending_buf[-20:]
                        continue

                if "<think>" in pending_buf:
                    before_t, after_t = pending_buf.split("<think>", 1)
                    if before_t:
                        streamed_visible.append(before_t)
                        emit({"type": "token", "content": before_t})
                    if "</think>" in after_t:
                        pending_buf = after_t.split("</think>", 1)[1].lstrip()
                    else:
                        pending_buf = ""
                        in_think_block = True
                        emit({"type": "status", "state": "thinking", "message": "Organizando resposta...", "step": self.model_name})
                    continue

                # Suprime streaming assim que detectar tag de ferramenta ou JSON de ação
                if (
                    "<jarvis" in pending_buf
                    or "```json" in pending_buf
                    or "<thin" in pending_buf
                    or '{"tool"' in pending_buf
                    or '{ "tool"' in pending_buf
                ):
                    if (
                        ACTION_TAG_OPEN in pending_buf
                        or ('```json' in pending_buf and '"tool"' in pending_buf)
                        or '{"tool"' in pending_buf
                        or '{ "tool"' in pending_buf
                    ):
                        before = (
                            pending_buf.split(ACTION_TAG_OPEN)[0]
                            .split("```json")[0]
                            .split('{"tool"')[0]
                            .split('{ "tool"')[0]
                        )
                        if before:
                            streamed_visible.append(before)
                            emit({"type": "token", "content": before})
                        pending_buf = ""
                        suppress_stream = True
                        emit({
                            "type": "status",
                            "state": "working",
                            "message": "Acionando Super Studio...",
                            "step": "Executando ferramenta",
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

        if pending_buf and not suppress_stream and not in_think_block:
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
            final_reply = visible_text or self._strip_think_tags(raw_text)

        if final_reply:
            self.memory.add_message(session_id, "assistant", final_reply)
            self._schedule_auto_summary(session_id)

        emit({"type": "done"})
