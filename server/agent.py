#!/usr/bin/env python3
"""
J.A.R.V.I.S. Mobile - Coordenador Neural Multi-Skill, Propostas, Prospecção & Mini-CRM (Fase 5)
Otimizado para Qwen 3.5 2B (Q4_K_M) em CPU ARM64:
  - Modo Ação com JSON Garantido + Multi-Ações em 1 frase ({"actions": [...]})
  - Visão Raio-X da página (mapa numerado de seções) + Edição Cirúrgica Universal
  - 4 Motores de Geometria CSS + Salvar Estilo Próprio + Leitor de Link (URL -> Studio)
  - Pacote de Prospecção em 1 Comando (Demo + GitHub Pages + Proposta + 3 Scripts + CRM)
  - Fast-Path instantâneo (0s) + Modo Conversa leve com blindagem anti-HTML + KV Cache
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

from github_publisher import get_github_status, publish_to_github_pages
from memory import MemoryStore
from projects import ProjectManager
from studio.skills.catalog import detect_skills_from_text, get_catalog_summary
from studio.url_importer import import_from_url

ACTION_TAG_OPEN = "<jarvis_action>"

# Prompt fixo do Modo Conversa (curto para máximo reaproveitamento de KV Cache)
CHAT_SYSTEM_PROMPT = """Você é o J.A.R.V.I.S., diretor de arte, especialista em sites/cardápios/sistemas digitais e sócio comercial local rodando no celular Android.
Responda sempre em português do Brasil, de forma clara, direta, amigável e profissional.
NUNCA escreva código HTML, CSS ou JavaScript cru no chat — para criar ou alterar sites você usa o Super Studio Neural integrado."""

# Prompt fixo do Modo Ação JSON (enviado ao llama-server com response_format=json_object)
ACTION_SYSTEM_HEADER = """Você é o motor de decisão JSON do J.A.R.V.I.S. Super Studio Neural.
Sua ÚNICA tarefa é retornar JSON válido para acionar ferramentas do Super Studio:
- Para 1 ação: {"tool": "...", "args": {...}}
- Para 2 ou mais ações na mesma frase (ex: editar E publicar E salvar cliente): {"actions": [{"tool": "...", "args": {...}}, {"tool": "...", "args": {...}}]}
REGRAS ABSOLUTAS:
- Retorne APENAS JSON puro começando com { e terminando com }.
- NUNCA escreva HTML, CSS, JavaScript, markdown ou texto fora do JSON.
- Preencha valores reais e criativos em português do Brasil (nunca "Lorem Ipsum").
- Respeite exatamente as cores, geometria, nome, nicho, preços e detalhes pedidos pelo usuário.
- Se houver texto de print/PDF (OCR), inclua TODOS os itens e preços reais em "items"."""

# Moldes enxutos injetados diretamente no system prompt do Modo Ação
TOOL_SCHEMAS: Dict[str, str] = {
    "create_studio_site": (
        '{"tool":"create_studio_site","args":{'
        '"name":"Nome criativo da marca",'
        '"architecture":"cardapio_delivery|landing_vendas|institucional_servicos|catalogo_loja|portfolio_criativo|dashboard_analytics|biolink_pro|convite_evento|monte_seu|catalogo_comparador|quiz_funil|simulador_calc|blog_portal|recibo_orcamento|area_vip",'
        '"niche":"pizzaria|hamburgueria|acai|sushi|cafeteria_doceria|barbearia|clinica|academia_personal|advocacia|imobiliaria|moda_varejo|tech_saas|oficina_auto|pet_shop|assistencia_tech|estetica_beleza|fotografo|eventos_convites|reformas_servicos|suplementos_fit|geral",'
        '"art_style":"food_vibrante|luxo_editorial|cyber_futurista|minimal_apple|organico_natural|corporativo_premium|neon_dark|glass_moderno|barber_classic|pastel_doceria",'
        '"design_engine":"default|neobrutalism|glass3d|editorial_luxo|cyber_hud",'
        '"theme_toggle":false,'
        '"multi_tab":false,'
        '"pin_code":"",'
        '"pix_key":"",'
        '"open_hours":"",'
        '"loyalty_goal":0,'
        '"menu_layout":"lista_ifood|grade_visual|carrossel_destaques|editorial_fino",'
        '"background_fx":"aurora|mesh|grid_neon|particles|waves|dots|spotlight|grain|liquid_glass|clean",'
        '"mode":"dark|light",'
        '"bg_color":"#09090b",'
        '"primary_color":"#dc2626",'
        '"secondary_color":"#f59e0b",'
        '"tagline":"Frase de impacto curta",'
        '"whatsapp":"11999999999",'
        '"items":[{"name":"Item","category":"Categoria","desc":"Descrição apetitosa","price":"R$ 49,90","tags":["Mais Pedido"]}]'
        '}}'
    ),
    "edit_studio_site": (
        '{"tool":"edit_studio_site","args":{'
        '"slug":"slug-do-projeto",'
        '"name":"Novo nome opcional",'
        '"tagline":"Nova frase opcional",'
        '"design_engine":"default|neobrutalism|glass3d|editorial_luxo|cyber_hud",'
        '"theme_toggle":true,'
        '"multi_tab":false,'
        '"pin_code":"1234",'
        '"pix_key":"chave-pix-opcional",'
        '"open_hours":"18:00-23:30",'
        '"neighborhood_fees":[{"name":"Centro","fee":5},{"name":"Zona Sul","fee":8}],'
        '"loyalty_goal":10,'
        '"primary_color":"#ef4444",'
        '"secondary_color":"#f59e0b",'
        '"bg_color":"#09090b",'
        '"mode":"dark|light",'
        '"background_fx":"aurora|mesh|grid_neon|particles|waves|dots|spotlight|grain|liquid_glass|clean",'
        '"menu_layout":"lista_ifood|grade_visual|carrossel_destaques|editorial_fino",'
        '"update_item":{"index":1,"price":"R$ 59,90"},'
        '"add_items":[{"name":"Novo Item","category":"Cat","desc":"Desc","price":"R$ 39,90"}],'
        '"remove_item":"nome ou indice",'
        '"update_section":{"index":0,"block":"nome_bloco","data":{"title":"Novo título","headline":"Nova manchete"}},'
        '"move_section":{"from_index":3,"to_index":1,"block":"testimonials","direction":"up|down|top|bottom"},'
        '"add_section":{"block":"discount_wheel|interactive_quiz|live_calculator|build_your_own|catalog_filter_compare|social_proof_toast|gallery_lightbox_video|blog_articles|timeline_story|booking_pro|event_gifts_pix|biolink_media|receipt_builder|job_triage_form|before_after|countdown_offer|faq_accordion|pricing_table","position":"after_hero","data":{"title":"Título"}},'
        '"remove_section":"nome_bloco ou indice_0based"'
        '}}'
    ),
    "save_custom_style": '{"tool":"save_custom_style","args":{"name":"Nome do Estilo","slug":"slug-opcional"}}',
    "apply_custom_style": '{"tool":"apply_custom_style","args":{"name":"Nome do Estilo","slug":"slug-opcional"}}',
    "list_custom_styles": '{"tool":"list_custom_styles","args":{}}',
    "clone_from_url": '{"tool":"clone_from_url","args":{"url":"https://...","design_engine":"default|neobrutalism|glass3d|editorial_luxo|cyber_hud"}}',
    "prospect_pack": (
        '{"tool":"prospect_pack","args":{'
        '"business":"Nome da Empresa","client_name":"Nome opcional","niche":"pizzaria|hamburgueria|barbearia|clinica|etc",'
        '"price":"R$ 297,00","whatsapp":"11999999999"}}'
    ),
    "undo_project": '{"tool":"undo_project","args":{"slug":"slug-do-projeto"}}',
    "create_proposal": (
        '{"tool":"create_proposal","args":{'
        '"client_name":"Nome do cliente","business":"Nome da empresa","price":"R$ 297,00",'
        '"recurring":"Pagamento único","deadline":"48 horas","project_slug":"slug-opcional","whatsapp":"11999999999"}}'
    ),
    "save_client": (
        '{"tool":"save_client","args":{'
        '"name":"Nome","business":"Empresa","whatsapp":"11999999999","project_slug":"slug",'
        '"price":297,"recurring":50,"status":"lead|negotiating|closed|delivered","renewal_date":"2027-01-25","notes":"Obs"}}'
    ),
    "list_clients": '{"tool":"list_clients","args":{}}',
    "configure_link": (
        '{"tool":"configure_link","args":{'
        '"slug":"slug-do-projeto","custom_link":"meu-link-curto",'
        '"seo_title":"Marca • Site Oficial","seo_description":"Peça online no WhatsApp!"}}'
    ),
    "clone_project": (
        '{"tool":"clone_project","args":{'
        '"source_slug":"slug-origem","new_name":"Nova Marca","primary_color":"#10b981"}}'
    ),
    "publish_github": '{"tool":"publish_github","args":{"slug":"slug-do-projeto"}}',
    "save_memory": '{"tool":"save_memory","args":{"key":"whatsapp","value":"11999999999"}}',
    "open_preview": '{"tool":"open_preview","args":{"slug":"slug-do-projeto"}}',
    "list_projects": '{"tool":"list_projects","args":{}}',
    "list_skills": '{"tool":"list_skills","args":{}}',
}

# Mapa de cores em português para enriquecimento preciso (bg_color, primary_color, secondary_color)
PT_ACCENT_COLORS: List[Tuple[str, str]] = [
    ("vermelho", "#dc2626"),
    ("vermelha", "#dc2626"),
    ("rubro", "#b91c1c"),
    ("vinho", "#881337"),
    ("bordo", "#881337"),
    ("dourado", "#f59e0b"),
    ("dourada", "#f59e0b"),
    ("ouro", "#d97706"),
    ("amarelo", "#eab308"),
    ("amarela", "#eab308"),
    ("laranja", "#f97316"),
    ("azul marinho", "#1e3a8a"),
    ("azul", "#2563eb"),
    ("ciano", "#06b6d4"),
    ("turquesa", "#14b8a6"),
    ("verde", "#16a34a"),
    ("esmeralda", "#10b981"),
    ("roxo", "#9333ea"),
    ("roxa", "#9333ea"),
    ("violeta", "#7c3aed"),
    ("lilas", "#a855f7"),
    ("rosa", "#ec4899"),
    ("pink", "#ec4899"),
    ("marrom", "#92400e"),
    ("cafe", "#78350f"),
    ("prata", "#94a3b8"),
]

NICHE_DEFAULT_BRANDS: Dict[str, str] = {
    "pizzaria": "Pizzaria Forno Nobre",
    "hamburgueria": "Brasa Artesanal Burger",
    "acai": "Açaí Tropical Prime",
    "sushi": "Kuro Sushi House",
    "cafeteria_doceria": "Ateliê Doce & Café",
    "barbearia": "Barbearia Imperial",
    "clinica": "Clínica Vida & Saúde",
    "academia_personal": "Arena Fit Performance",
    "advocacia": "Monteiro & Associados",
    "imobiliaria": "Prime Imóveis Exclusivos",
    "moda_varejo": "Atelier Urban Store",
    "tech_saas": "NovaTech Digital",
    "oficina_auto": "Garage Pro Auto Center",
    "pet_shop": "Pet Care Boutique",
    "assistencia_tech": "FixCell Assistência Express",
    "estetica_beleza": "Studio Lumière Estética",
    "fotografo": "Studio Lente Criativa",
    "eventos_convites": "Celebration Convite Digital",
    "reformas_servicos": "Mestre Obras & Reformas",
    "suplementos_fit": "PowerLab Suplementos",
    "geral_negocios": "Marca Premium Digital",
    "geral": "Marca Premium Digital",
}


def _strip_accents(text: str) -> str:
    nfkd = unicodedata.normalize("NFKD", text or "")
    return "".join(ch for ch in nfkd if not unicodedata.combining(ch))


def _norm_cmd(text: str) -> str:
    clean = _strip_accents(text).lower()
    clean = re.sub(r"[^\w\s]", " ", clean)
    return re.sub(r"\s+", " ", clean).strip()


def _extract_colors_from_prompt(text: str) -> Dict[str, str]:
    """Extrai paleta explícita citada pelo usuário em português (ex: preto, vermelho e dourado)."""
    norm = _norm_cmd(text)
    result: Dict[str, str] = {}

    if re.search(r"\b(preto|preta|escuro|escura|dark|black|grafite)\b", norm):
        result["mode"] = "dark"
        result["bg_color"] = "#09090b"
    elif re.search(r"\b(branco|branca|claro|clara|light|white)\b", norm):
        result["mode"] = "light"
        result["bg_color"] = "#f8fafc"

    # Encontra cores de destaque na ordem em que aparecem no texto do usuário
    found_positions: List[Tuple[int, str]] = []
    for word, hex_val in PT_ACCENT_COLORS:
        m = re.search(rf"\b{re.escape(word)}\b", norm)
        if m:
            found_positions.append((m.start(), hex_val))

    found_positions.sort(key=lambda item: item[0])
    unique_hex: List[str] = []
    for _, hx in found_positions:
        if hx not in unique_hex:
            unique_hex.append(hx)

    # Também captura códigos hex explícitos (#ff0000) se o usuário informou
    for hx in re.findall(r"#[0-9a-fA-F]{6}\b", text or ""):
        hx_low = hx.lower()
        if hx_low not in unique_hex:
            unique_hex.append(hx_low)

    if len(unique_hex) >= 1:
        result["primary_color"] = unique_hex[0]
    if len(unique_hex) >= 2:
        result["secondary_color"] = unique_hex[1]

    return result


def _extract_brand_name_from_prompt(text: str, niche_key: str) -> str:
    """Tenta extrair o nome da marca quando o usuário informou (ex: 'para a Pizzaria X', 'chamado Y')."""
    patterns = [
        r"(?:chamado|chamada|nome)\s+[\"']?([A-ZÀ-Ýa-zà-ÿ0-9][A-Za-zÀ-ÿ0-9 &'’.-]{1,40})",
        r"(?:(?:para|pra)\s+(?:(?:a|o)\s+)?|(?:da|do)\s+)((?:pizzaria|hamburgueria|barbearia|cl[ií]nica|academia|studio|est[uú]dio|loja|cafeteria|doceria|pet\s*shop|oficina|a[çc]a[ií]|sushi)\s+[A-ZÀ-Ýa-zà-ÿ][A-Za-zÀ-ÿ0-9 &'’.-]{1,35})",
    ]
    stop_tail = re.compile(
        r"\b(?:com|cores|cor|no\s+estilo|estilo|fundo|modo|whatsapp|preto|vermelho|dourado|azul|verde|completo|completa|responsivo|moderno|e\s+enviei)\b",
        re.IGNORECASE,
    )
    generic_tails = {"artesanal", "gourmet", "moderna", "moderno", "completa", "completo", "top", "premium", "profissional"}
    for pat in patterns:
        m = re.search(pat, text or "", flags=re.IGNORECASE)
        if m:
            cand = stop_tail.split(m.group(1))[0].strip(" ,.;:-–—\"'")
            parts = _norm_cmd(cand).split()
            if (
                len(parts) >= 2
                and parts[-1] not in generic_tails
                and 4 <= len(cand) <= 45
                and _norm_cmd(cand) not in ("uma pizzaria", "um restaurante", "uma loja", "uma hamburgueria", "uma barbearia")
            ):
                return cand[:1].upper() + cand[1:]
    return NICHE_DEFAULT_BRANDS.get(niche_key, "Projeto Premium")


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

        if re.match(
            r"^(?:jarvis\s+)?(?:desfaz|desfazer|desfaca|volta(?:r)?\s+(?:a\s+)?versao(?:\s+anterior)?|volta\s+como\s+estava)$",
            cmd,
        ):
            return {"tool": "undo_project", "args": {}}

        if re.match(
            r"^(?:jarvis\s+)?(?:(?:mostra|mostrar|lista|listar|ver|quais(?:\s+sao)?)\s+)?(?:os\s+|meus\s+)?projetos(?:\s+criados|\s+atuais)?$",
            cmd,
        ):
            return {"tool": "list_projects", "args": {}}

        if re.match(
            r"^(?:jarvis\s+)?(?:(?:mostra|mostrar|lista|listar|ver|abre|abrir|quais(?:\s+sao)?)\s+)?(?:(?:os\s+|meus\s+)?clientes|crm|mini\s*crm|(?:meu\s+)?faturamento)$",
            cmd,
        ):
            return {"tool": "list_clients", "args": {}}

        if re.match(
            r"^(?:jarvis\s+)?(?:abre|abrir|mostra|mostrar|ver)\s+(?:o\s+)?(?:preview|site|projeto|cardapio)(?:\s+atual|\s+ultimo)?$",
            cmd,
        ):
            return {"tool": "open_preview", "args": {}}

        if re.match(
            r"^(?:jarvis\s+)?(?:publica|publicar|publique|coloca|colocar|sobe|subir)\s+(?:(?:o\s+|esse\s+|este\s+)?(?:site|projeto|cardapio|ultimo|atual)\s+)?(?:no\s+github(?:\s+pages)?|no\s+ar|online)$",
            cmd,
        ):
            return {"tool": "publish_github", "args": {}}

        if re.match(
            r"^(?:jarvis\s+)?(?:(?:mostra|mostrar|lista|listar|quais(?:\s+sao)?)\s+)?(?:as\s+|suas\s+)?skills(?:\s+do\s+studio)?$",
            cmd,
        ):
            return {"tool": "list_skills", "args": {}}

        if re.match(
            r"^(?:jarvis\s+)?(?:(?:mostra|mostrar|lista|listar|ver|quais(?:\s+sao)?)\s+)?(?:os\s+|meus\s+)?estilos(?:\s+salvos)?$",
            cmd,
        ):
            return {"tool": "list_custom_styles", "args": {}}

        return None

    # ---- Detecção de Intenções (Ação vs Conversa) ----

    def _is_pure_question(self, norm: str) -> bool:
        """Retorna True se o usuário está fazendo uma pergunta/dúvida e não mandando executar algo."""
        question_starts = (
            "como ", "o que ", "oq ", "o q ", "por que ", "porque ", "qual ", "quais ",
            "quanto ", "quando ", "onde ", "me explica", "explica ", "pode explicar",
            "voce consegue", "vc consegue", "da pra ", "dicas ", "ideias ", "sugestoes ",
        )
        action_verbs = (
            "cria ", "criar ", "crie ", "monta ", "montar ", "monte ", "gera ", "gerar ", "gere ",
            "faz ", "faca ", "fazer ", "muda ", "mudar ", "mude ", "altera ", "alterar ", "altere ",
            "troca ", "trocar ", "troque ", "edita ", "editar ", "adiciona ", "adicionar ",
            "remove ", "remover ", "tira ", "clona ", "clonar ", "publica ", "publicar ",
            "desfaz", "cadastra ", "cadastrar ", "lembra ", "salva ", "salvar ", "aplica ", "aplicar ",
            "importa ", "importar ", "prospecta", "move ", "mover ", "sobe ", "desce ",
        )
        if any(norm.startswith(q) for q in question_starts):
            if not any(v in f" {norm} " or norm.startswith(v) for v in action_verbs):
                return True
        return False

    def _detect_intents(self, user_message: str, has_ocr: bool, has_projects: bool) -> List[str]:
        norm = _norm_cmd(user_message)
        if not has_ocr and self._is_pure_question(norm):
            return []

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

        # 0. Pacote de Prospecção em 1 Comando
        if has_any((
            "pacote de prospeccao", "kit prospeccao", "kit de prospeccao", "pack prospeccao",
            "pack comercial", "pacote comercial", "prospectar", "prospeccao completa",
        )):
            add("prospect_pack")

        # 0.5 Leitor de Link (URL -> Super Studio)
        has_url = bool(re.search(r"https?://[^\s<>\"']+", user_message or "", flags=re.IGNORECASE))
        if has_url and has_any((
            "clona", "clonar", "importa", "importar", "refaz", "refazer", "melhora", "melhorar",
            "transforma", "transformar", "cria", "criar", "copia", "copiar", "le ", "ler ",
            "linktree", "instabio", "bio", "site", "cardapio", "pagina", "puxa", "extrai",
        )):
            add("clone_from_url")

        # 0.8 DNA de Agência: Salvar / Aplicar / Listar Estilos Próprios
        if has_any(("meus estilos", "estilos salvos", "lista estilos", "listar estilos")):
            add("list_custom_styles")
        elif has_projects and has_any(("salva", "salvar", "guarda", "guardar")) and has_any(("estilo", "paleta", "dna", "visual")) and has_any(("como", "nome", "chamado", "meu estilo", "esse estilo", "este estilo")):
            add("save_custom_style")
        elif has_projects and has_any(("aplica", "aplicar", "usa", "usar", "coloca", "colocar")) and has_any(("meu estilo", "estilo salvo", "estilo ", "dna ")):
            # Se o usuário citou um motor de geometria nativo em vez de estilo salvo, vai para edit_studio_site
            if not has_any(("neobrutal", "glass3d", "glass 3d", "editorial luxo", "cyber hud", "cyberpunk")):
                if self.memory.list_custom_styles():
                    add("apply_custom_style")

        # 1. Proposta comercial (se não for prospect_pack)
        if "prospect_pack" not in intents and has_any(("proposta", "orcamento comercial", "apresentacao comercial", "fechar cliente")):
            add("create_proposal")

        # 2. CRM / Clientes
        if has_any((
            "cadastra cliente", "cadastrar cliente", "salva cliente", "salvar cliente",
            "novo cliente", "crm", "faturamento", "mensalidade", "renovacao", "meus clientes",
            "lista clientes", "listar clientes", "fechou o cliente", "cliente fechou",
        )):
            if has_any(("lista", "mostra", "ver", "quais", "faturamento", "resumo")):
                add("list_clients")
            else:
                add("save_client")

        # 3. Clonar projeto existente
        if "clone_from_url" not in intents and has_any(("clona", "clonar", "clone", "duplica", "duplicar", "copia o site", "copiar o site", "baseado no", "igual ao")):
            add("clone_project")

        # 4. Criar site / cardápio / convite / catálogo / landing / mini-sistema / OCR
        create_verbs = (
            "cria", "criar", "crie", "monta", "montar", "monte", "gera", "gerar", "gere",
            "faz", "faca", "fazer", "quero um", "quero uma", "preciso de um", "preciso de uma",
            "constroi", "construir", "desenvolve", "desenvolver", "produz",
        )
        site_nouns = (
            "site", "cardapio", "landing", "pagina", "portfolio", "catalogo", "convite",
            "biolink", "link na bio", "dashboard", "loja", "hamburgueria", "pizzaria",
            "acai", "sushi", "barbearia", "clinica", "academia", "estetica", "pet shop",
            "oficina", "imobiliaria", "advocacia", "advogado", "dentista", "personal",
            "nutricionista", "salao", "manicure", "doceria", "cafeteria", "restaurante",
            "lanchonete", "padaria", "marmitaria", "churrascaria", "sorveteria", "mecanica",
            "construtora", "fotografo", "fotografia", "evento", "casamento", "aniversario",
            "print", "ocr", "pdf", "monte o seu", "monte seu", "quiz", "simulador",
            "calculadora", "blog", "recibo", "orcamento", "area vip", "atacado",
            "comparador", "trabalhe conosco", "vagas", "sistema", "portal",
        )
        if "prospect_pack" not in intents and "clone_from_url" not in intents and (has_ocr or (has_any(create_verbs) and has_any(site_nouns))):
            if "create_proposal" not in intents or has_any(("site", "cardapio", "landing", "convite", "catalogo", "print", "pdf", "recibo", "quiz", "simulador")):
                add("create_studio_site")

        # 5. Edição cirúrgica de projeto existente (se NÃO estiver criando um novo do zero)
        if has_projects and "create_studio_site" not in intents and "prospect_pack" not in intents and "clone_from_url" not in intents and has_any((
            "muda", "mudar", "mude", "altera", "alterar", "altere", "troca", "trocar", "troque",
            "edita", "editar", "edite", "atualiza", "atualizar", "adiciona", "adicionar", "adicione",
            "coloca", "colocar", "coloque", "remove", "remover", "tira", "tirar", "deixa", "deixar",
            "ativa", "ativar", "desativa", "desativar", "liga", "desliga",
            "aumenta", "diminui", "corrige", "corrigir", "move", "mover", "sobe", "desce", "reordena",
            "protege", "tranca", "transforma",
        )) and has_any((
            "cor", "cores", "preco", "valor", "fundo", "background", "layout", "modo claro", "modo escuro",
            "dark", "light", "antes e depois", "contador", "cupom", "borda", "meio a meio",
            "primeiro", "segundo", "terceiro", "ultimo", "item", "secao", "bloco", "tagline",
            "slogan", "titulo", "whatsapp", "site", "cardapio", "projeto", "nome", "fonte",
            "som", "sons", "animacao", "grade", "lista", "carrossel", "editorial",
            "pizza", "burger", "lanche", "prato", "bebida", "acai", "sushi", "entrega", "taxa",
            "neobrutal", "glass", "cyber", "hud", "geometria", "motor", "roleta", "quiz",
            "calculadora", "simulador", "pix", "horario", "bairro", "fidelidade", "pin", "senha",
            "aba", "abas", "depoimento", "galeria", "blog", "timeline", "historia", "agenda",
            "agendamento", "presente", "recibo", "vaga", "trabalhe", "prova social", "toast",
            "notificacao", "alternador", "tema", "cima", "baixo", "topo", "ordem", "posicao",
        )):
            add("edit_studio_site")

        # 6. Desfazer
        if has_projects and has_any(("desfaz", "desfazer", "desfaca", "versao anterior", "reverte", "reverter")):
            add("undo_project")

        # 7. Link personalizado / QR / prévia WhatsApp
        if has_projects and "create_studio_site" not in intents and "clone_from_url" not in intents and has_any(("link", "url", "dominio", "slug", "previa", "seo")) and has_any(("muda", "altera", "troca", "configura", "personaliza", "define", "coloca")):
            add("configure_link")

        # 8. Publicar no GitHub Pages
        if "prospect_pack" not in intents and has_any(("publica", "publicar", "publique", "colocar no ar", "coloca no ar", "sobe no github", "subir no github", "github pages")):
            add("publish_github")

        # 9. Salvar na Super Memória
        if "save_custom_style" not in intents and has_any(("lembra que", "lembre que", "guarda que", "salva na memoria", "anota que", "salva meu", "guarda meu")):
            add("save_memory")

        # 10. Abrir preview / listar projetos / listar skills
        if has_projects and has_any(("abre o preview", "abrir o preview", "mostra o preview", "abre o site", "mostra o site")):
            add("open_preview")
        if has_any(("meus projetos", "lista projetos", "listar projetos", "quais projetos")):
            add("list_projects")
        if has_any(("quais skills", "lista skills", "listar skills", "catalogo do studio")):
            add("list_skills")

        return intents[:3]

    # ---- Enriquecimento Inteligente & Fallback Determinístico para Super Studio Neural ----

    def _detect_design_engine(self, norm_msg: str) -> str:
        if any(k in norm_msg for k in ("neobrutal", "neo brutal", "brutalismo", "brutalist", "estilo pop")):
            return "neobrutalism"
        if any(k in norm_msg for k in ("glass3d", "glass 3d", "vidro 3d", "apple glass", "estilo ios", "translúcido 3d", "translucido 3d")):
            return "glass3d"
        if any(k in norm_msg for k in ("editorial luxo", "luxo editorial", "estilo revista", "vogue", "alta costura")):
            return "editorial_luxo"
        if any(k in norm_msg for k in ("cyber hud", "cyber_hud", "cyberpunk", "sci fi", "scifi", "terminal hud", "estilo hud")):
            return "cyber_hud"
        return ""

    def _enrich_studio_args(self, tool: str, args: Dict[str, Any], user_message: str) -> Dict[str, Any]:
        """Garante que cores, geometria, nicho, arquitetura, layout, efeitos e configs Pro sejam 100% aplicados."""
        enriched = dict(args or {})
        color_hints = _extract_colors_from_prompt(user_message)
        norm_msg = _norm_cmd(user_message)
        engine_hint = self._detect_design_engine(norm_msg)

        # Extratores comuns de Phase 5 (design_engine, theme_toggle, multi_tab, pin_code, pix_key, loyalty_goal)
        if tool in ("create_studio_site", "create_site", "edit_studio_site", "update_site", "clone_from_url"):
            if engine_hint and not enriched.get("design_engine"):
                enriched["design_engine"] = engine_hint
            if any(k in norm_msg for k in ("alternar tema", "trocar tema", "botao claro e escuro", "dark light", "claro e escuro")) and enriched.get("theme_toggle") is None:
                enriched["theme_toggle"] = True
            if any(k in norm_msg for k in ("multi abas", "multiabas", "modo abas", "site em abas", "navegacao por abas", "varias abas")) and enriched.get("multi_tab") is None:
                enriched["multi_tab"] = True
            if not enriched.get("pin_code"):
                pin_m = re.search(r"\b(?:senha|pin)\s*(?:de\s*acesso\s*)?(?:e|eh|=|:|para|pra|for)?\s*[\"']?([A-Za-z0-9]{3,12})[\"']?", user_message or "", flags=re.IGNORECASE)
                if pin_m and pin_m.group(1).lower() not in ("vip", "para", "com", "protegido", "site", "area"):
                    enriched["pin_code"] = pin_m.group(1)
            if not enriched.get("pix_key"):
                pix_m = re.search(r"\b(?:chave\s*)?pix\s*(?:e|eh|=|:|para|pra)?\s*[\"']?([^\s,\"']{5,80})[\"']?", user_message or "", flags=re.IGNORECASE)
                if pix_m and pix_m.group(1).lower() not in ("copia", "cola", "automatico", "com", "para", "presente", "presentes", "checkout"):
                    enriched["pix_key"] = pix_m.group(1)
            if "fidelidade" in norm_msg and not enriched.get("loyalty_goal"):
                loy_m = re.search(r"(\d{1,2})\s*(?:selos|pedidos|carimbos|pontos)", norm_msg)
                enriched["loyalty_goal"] = int(loy_m.group(1)) if loy_m else 10

        if tool in ("create_studio_site", "create_site"):
            detected = detect_skills_from_text(user_message)

            if color_hints.get("mode"):
                enriched["mode"] = color_hints["mode"]
            if color_hints.get("bg_color"):
                enriched["bg_color"] = color_hints["bg_color"]
            if color_hints.get("primary_color"):
                enriched["primary_color"] = color_hints["primary_color"]
            if color_hints.get("secondary_color"):
                enriched["secondary_color"] = color_hints["secondary_color"]

            if not enriched.get("niche") or (detected["niche"] != "geral_negocios" and enriched.get("niche") != detected["niche"]):
                enriched["niche"] = detected["niche"]
            if not enriched.get("architecture"):
                enriched["architecture"] = detected["architecture"]
            if not enriched.get("art_style"):
                enriched["art_style"] = detected["art_style"]

            raw_name = str(enriched.get("name") or "").strip()
            norm_name = _norm_cmd(raw_name)
            stale_mismatch = (
                not raw_name
                or norm_name in ("novo projeto", "minha marca", "nome", "nome criativo da marca")
                or ("burger" in norm_name and "burger" not in norm_msg and "hamburgu" not in norm_msg)
                or ("brasa" in norm_name and "brasa" not in norm_msg)
            )
            if stale_mismatch:
                enriched["name"] = _extract_brand_name_from_prompt(user_message, enriched["niche"])

        elif tool in ("edit_studio_site", "update_site"):
            if color_hints.get("mode") and not enriched.get("mode"):
                enriched["mode"] = color_hints["mode"]
            if color_hints.get("bg_color") and not enriched.get("bg_color") and ("fundo" in norm_msg or "preto" in norm_msg or "branco" in norm_msg):
                enriched["bg_color"] = color_hints["bg_color"]
            if color_hints.get("primary_color") and not enriched.get("primary_color"):
                enriched["primary_color"] = color_hints["primary_color"]
            if color_hints.get("secondary_color") and not enriched.get("secondary_color"):
                enriched["secondary_color"] = color_hints["secondary_color"]

            # Efeitos sonoros explícitos
            if "som" in norm_msg or "sons" in norm_msg:
                if any(w in norm_msg for w in ("desativa", "desliga", "tira", "remove", "sem som")):
                    enriched["sound_fx"] = False
                elif any(w in norm_msg for w in ("ativa", "liga", "coloca", "com som")):
                    enriched["sound_fx"] = True

            # Layouts de cardápio explícitos
            if not enriched.get("menu_layout"):
                if "grade" in norm_msg:
                    enriched["menu_layout"] = "grade_visual"
                elif "carrossel" in norm_msg:
                    enriched["menu_layout"] = "carrossel_destaques"
                elif "editorial" in norm_msg and not engine_hint:
                    enriched["menu_layout"] = "editorial_fino"
                elif "ifood" in norm_msg or "lista" in norm_msg:
                    enriched["menu_layout"] = "lista_ifood"

            # Backgrounds explícitos
            if not enriched.get("background_fx"):
                for kw, bg_id in (
                    ("aurora", "aurora"), ("particula", "particles"), ("grid", "grid_neon"),
                    ("onda", "waves"), ("waves", "waves"), ("mesh", "mesh"),
                    ("spotlight", "spotlight"), ("liquid", "liquid_glass"), ("limpo", "clean"),
                ):
                    if kw in norm_msg:
                        enriched["background_fx"] = bg_id
                        break

            # Seções especiais solicitadas diretamente (Fase 3 + Fase 5)
            if not enriched.get("add_section") and any(w in norm_msg for w in ("adiciona", "coloca", "inclui", "bota", "ativa")):
                sec_shortcuts = (
                    ("roleta", "discount_wheel", {"title": "Roleta de Descontos"}),
                    ("quiz", "interactive_quiz", {"title": "Diagnóstico Interativo"}),
                    ("calculadora", "live_calculator", {"title": "Simulador de Orçamento"}),
                    ("simulador", "live_calculator", {"title": "Simulador em Tempo Real"}),
                    ("monte o seu", "build_your_own", {"title": "Monte do Seu Jeito"}),
                    ("monte seu", "build_your_own", {"title": "Monte do Seu Jeito"}),
                    ("comparador", "catalog_filter_compare", {"title": "Catálogo & Comparador"}),
                    ("prova social", "social_proof_toast", {}),
                    ("notificacao", "social_proof_toast", {}),
                    ("blog", "blog_articles", {"title": "Artigos & Novidades"}),
                    ("linha do tempo", "timeline_story", {"title": "Nossa História"}),
                    ("nossa historia", "timeline_story", {"title": "Nossa História"}),
                    ("agendamento pro", "booking_pro", {"title": "Agende seu Horário"}),
                    ("lista de presentes", "event_gifts_pix", {"title": "Lista de Presentes via Pix"}),
                    ("recibo", "receipt_builder", {"doc_title": "Orçamento / Recibo Oficial"}),
                    ("trabalhe conosco", "job_triage_form", {"title": "Trabalhe Conosco"}),
                    ("vagas", "job_triage_form", {"title": "Trabalhe Conosco"}),
                    ("antes e depois", "before_after", {"title": "Veja a Transformação"}),
                    ("contador", "countdown_offer", {"title": "Oferta por Tempo Limitado"}),
                )
                for kw, blk, data_def in sec_shortcuts:
                    if kw in norm_msg:
                        enriched["add_section"] = {"block": blk, "data": data_def}
                        break

        elif tool == "clone_from_url":
            if not enriched.get("url"):
                um = re.search(r"https?://[^\s<>\"']+", user_message or "", flags=re.IGNORECASE)
                if um:
                    enriched["url"] = um.group(0).rstrip(".,;)")

        elif tool in ("create_proposal", "prospect_pack"):
            if not enriched.get("price"):
                pm = re.search(r"(?:r\$\s*)?(\d{2,5}(?:[.,]\d{2})?)\s*(?:reais)?", user_message, flags=re.IGNORECASE)
                if pm:
                    val = pm.group(1).replace(".", ",")
                    enriched["price"] = f"R$ {val}" if "," in val else f"R$ {val},00"

        return enriched

    def _build_fallback_action(self, primary_intent: str, user_message: str) -> Optional[Dict[str, Any]]:
        """Se o modelo 2B falhar em emitir JSON válido, monta a ação diretamente pelo Super Studio Neural."""
        if primary_intent == "create_studio_site":
            detected = detect_skills_from_text(user_message)
            colors = _extract_colors_from_prompt(user_message)
            name = _extract_brand_name_from_prompt(user_message, detected["niche"])
            args: Dict[str, Any] = {
                "name": name,
                "architecture": detected["architecture"],
                "niche": detected["niche"],
                "art_style": detected["art_style"],
                "whatsapp": self._default_whatsapp(),
            }
            args.update(colors)
            return {"tool": "create_studio_site", "args": args}

        if primary_intent == "clone_from_url":
            um = re.search(r"https?://[^\s<>\"']+", user_message or "", flags=re.IGNORECASE)
            if um:
                return {"tool": "clone_from_url", "args": {"url": um.group(0).rstrip(".,;)")}}

        if primary_intent == "prospect_pack":
            detected = detect_skills_from_text(user_message)
            name = _extract_brand_name_from_prompt(user_message, detected["niche"])
            return {"tool": "prospect_pack", "args": {"business": name, "niche": detected["niche"]}}

        if primary_intent in ("undo_project", "list_projects", "list_clients", "open_preview", "publish_github", "list_skills", "list_custom_styles"):
            return {"tool": primary_intent, "args": {}}

        return None

    # ---- Limpeza de <think> + Extração e Auto-Reparo de JSON ----

    def _strip_think_tags(self, text: str) -> str:
        cleaned = re.sub(r"<think>[\s\S]*?(?:</think>|$)", "", text, flags=re.IGNORECASE)
        return cleaned.strip()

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

    def _normalize_action_dict(self, obj: Dict[str, Any], default_tool: str = "") -> Optional[Dict[str, Any]]:
        tool = str(obj.get("tool") or default_tool).strip()
        if not tool:
            return None
        args = obj.get("args")
        if not isinstance(args, dict):
            args = {k: v for k, v in obj.items() if k != "tool"}
        return {"tool": tool, "args": args}

    def _normalize_actions_obj(self, obj: Any, default_tool: str = "") -> List[Dict[str, Any]]:
        if isinstance(obj, dict):
            if isinstance(obj.get("actions"), list):
                out: List[Dict[str, Any]] = []
                for item in obj["actions"][:4]:
                    if isinstance(item, dict):
                        norm = self._normalize_action_dict(item, "")
                        if norm:
                            out.append(norm)
                if out:
                    return out
            if obj.get("tool") or default_tool:
                norm = self._normalize_action_dict(obj, default_tool)
                return [norm] if norm else []
        elif isinstance(obj, list):
            out = []
            for item in obj[:4]:
                if isinstance(item, dict):
                    norm = self._normalize_action_dict(item, "")
                    if norm:
                        out.append(norm)
            return out
        return []

    def _parse_json_lenient_multi(self, raw: str, default_tool: str = "") -> List[Dict[str, Any]]:
        if not raw:
            return []
        candidate = raw.strip()

        try:
            obj = json.loads(candidate)
            acts = self._normalize_actions_obj(obj, default_tool)
            if acts:
                return acts
        except json.JSONDecodeError:
            pass

        repaired = (
            candidate.replace("\u201c", '"')
            .replace("\u201d", '"')
            .replace("\u2018", "'")
            .replace("\u2019", "'")
        )
        repaired = re.sub(r"//[^\n]*", "", repaired)
        repaired = re.sub(r",\s*([}\]])", r"\1", repaired)
        repaired = re.sub(r"[\r\n\t]+", " ", repaired)
        repaired = self._balance_json_delimiters(repaired)

        try:
            obj = json.loads(repaired)
            acts = self._normalize_actions_obj(obj, default_tool)
            if acts:
                return acts
        except json.JSONDecodeError:
            pass

        try:
            py_like = re.sub(r"\btrue\b", "True", repaired)
            py_like = re.sub(r"\bfalse\b", "False", py_like)
            py_like = re.sub(r"\bnull\b", "None", py_like)
            obj = ast.literal_eval(py_like)
            acts = self._normalize_actions_obj(obj, default_tool)
            if acts:
                return acts
        except Exception:
            pass

        return []

    def _parse_json_lenient(self, raw: str, default_tool: str = "") -> Optional[Dict[str, Any]]:
        acts = self._parse_json_lenient_multi(raw, default_tool)
        return acts[0] if acts else None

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

    def _extract_actions(self, text: str, default_tool: str = "") -> List[Dict[str, Any]]:
        clean = self._strip_think_tags(text)

        # 1. Tag <jarvis_action>...</jarvis_action>
        match = re.search(r"<jarvis_action>([\s\S]*?)</jarvis_action>", clean)
        if match:
            inner = match.group(1).strip()
            brace_pos = inner.find("{")
            if brace_pos != -1:
                parsed = self._parse_json_lenient_multi(inner[brace_pos:], default_tool)
                if parsed:
                    return parsed

        # 2. Tag aberta sem fechamento
        if ACTION_TAG_OPEN in clean:
            after = clean.split(ACTION_TAG_OPEN, 1)[1].split("</jarvis_action>", 1)[0].strip()
            brace_pos = after.find("{")
            if brace_pos != -1:
                parsed = self._parse_json_lenient_multi(self._extract_balanced_object(after, brace_pos) or "", default_tool)
                if parsed:
                    return parsed

        # 3. Bloco markdown ```json {...} ```
        code_match = re.search(r"```(?:json)?\s*(\{[\s\S]*?\})\s*```", clean)
        if code_match:
            parsed = self._parse_json_lenient_multi(code_match.group(1), default_tool)
            if parsed:
                return parsed

        # 4. JSON direto (padrão do response_format: json_object)
        brace_pos = clean.find("{")
        if brace_pos != -1:
            raw_obj = self._extract_balanced_object(clean, brace_pos)
            parsed = self._parse_json_lenient_multi(raw_obj or "", default_tool)
            if parsed:
                return parsed

        return []

    def _extract_action(self, text: str, default_tool: str = "") -> Optional[Dict[str, Any]]:
        acts = self._extract_actions(text, default_tool)
        return acts[0] if acts else None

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

    def _looks_like_raw_html(self, text: str) -> bool:
        low = (text or "").lower()
        return any(sig in low for sig in ("<!doctype html", "<html", "```html", "<head>", "<style>"))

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
        raw_args = action.get("args") if isinstance(action.get("args"), dict) else {}
        args = self._enrich_studio_args(tool, raw_args, user_message)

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
            theme = spec.get("theme") or {}
            palette_info = ""
            if theme.get("primary_color") or theme.get("secondary_color"):
                palette_info = f"\n**Paleta aplicada:** fundo `{theme.get('bg_color', theme.get('mode', 'dark'))}` • destaque `{theme.get('primary_color', '')}`" + (
                    f" • secundária `{theme.get('secondary_color')}`" if theme.get("secondary_color") else ""
                )
            return (
                f"Pronto! Criei **{spec['name']}** (`{spec['slug']}`) no **Super Studio v2** e já abri o Preview ao vivo!\n"
                f"**Skills combinadas:** `{skills_used}`{palette_info}\n\n"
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

        if tool == "save_custom_style":
            slug = self._resolve_slug(str(args.get("slug") or ""))
            meta = self.projects.load_meta(slug) if slug else None
            if not meta:
                return "Ainda não há nenhum projeto aberto para salvar o estilo visual."
            style_name = str(args.get("name") or f"Estilo {meta.get('name', slug)}").strip()
            theme = dict(meta.get("theme") or {})
            art_style = str(meta.get("art_style") or "food_vibrante")
            design_engine = str(theme.get("design_engine") or "default")
            emit({"type": "status", "state": "working", "message": f"Salvando DNA visual '{style_name}'...", "step": "DNA de Agência"})
            saved = self.memory.save_custom_style(style_name, art_style, design_engine, theme)
            emit({"type": "memory_updated"})
            return (
                f"Estilo próprio salvo na Super Memória: **{saved['name']}**!\n"
                f"*(Motor: `{design_engine}` • Cor: `{theme.get('primary_color', '')}` • Fundo: `{theme.get('bg_color', '')}`)*\n\n"
                f"Agora você pode dizer *'aplica meu estilo {saved['name']}'* em qualquer outro projeto!"
            )

        if tool == "apply_custom_style":
            slug = self._resolve_slug(str(args.get("slug") or ""))
            style_name = str(args.get("name") or "").strip()
            style_row = self.memory.get_custom_style(style_name) if style_name else None
            if not style_row:
                all_styles = self.memory.list_custom_styles()
                if style_name:
                    needle = _norm_cmd(style_name)
                    for st in all_styles:
                        if needle in _norm_cmd(st["name"]):
                            style_row = st
                            break
                elif all_styles:
                    style_row = all_styles[0]
            if not style_row:
                return "Não encontrei esse estilo salvo. Diga *'salva esse estilo como Meu Estilo'* em um projeto primeiro ou diga *'meus estilos'* para ver os salvos."
            theme_cfg = dict(style_row.get("theme") or {})
            art = style_row.get("art_style") or theme_cfg.pop("art_style", None)
            eng = style_row.get("design_engine") or theme_cfg.get("design_engine")
            changes: Dict[str, Any] = {"apply_theme": theme_cfg}
            if art:
                changes["art_style"] = art
            if eng:
                changes["design_engine"] = eng
            emit({"type": "status", "state": "working", "message": f"Aplicando estilo '{style_row['name']}' em {slug}...", "step": "Aplicando DNA"})
            spec = self.projects.edit_studio_site(slug, changes)
            emit({"type": "preview_ready", "slug": spec["slug"], "name": spec["name"]})
            return f"Apliquei seu estilo salvo **{style_row['name']}** em **{spec['name']}** (`{spec['slug']}`) e atualizei o Preview!"

        if tool == "list_custom_styles":
            styles = self.memory.list_custom_styles()
            if not styles:
                return "Você ainda não salvou nenhum estilo próprio. Abra qualquer projeto bonito e diga: *'salva esse estilo como Luxo Dourado'*!"
            lines = []
            for st in styles:
                t = st.get("theme") or {}
                lines.append(
                    f"- **{st['name']}** — motor `{st.get('design_engine') or t.get('design_engine', 'default')}`, "
                    f"cor `{t.get('primary_color', '-')}`, fundo `{t.get('bg_color', '-')}`"
                )
            return "**Seus Estilos Próprios (DNA de Agência):**\n" + "\n".join(lines)

        if tool == "clone_from_url":
            url = str(args.get("url") or "").strip()
            if not url:
                return "Preciso do link completo (começando com `https://`) para importar e recriar no Super Studio!"
            emit({"type": "status", "state": "working", "message": "Lendo página e extraindo dados do link...", "step": "Leitor de Link"})
            try:
                imported = import_from_url(url)
            except Exception as exc:
                return f"⚠️ Não consegui ler o link informado: {exc}"
            studio_args = dict(imported.get("args") or {})
            for override_key in ("design_engine", "art_style", "primary_color", "secondary_color", "bg_color", "mode", "architecture", "theme_toggle", "multi_tab"):
                if args.get(override_key):
                    studio_args[override_key] = args[override_key]
            if not studio_args.get("whatsapp"):
                studio_args["whatsapp"] = self._default_whatsapp()
            emit({"type": "status", "state": "working", "message": f"Recriando {studio_args.get('name', 'Site')} no Super Studio Neural...", "step": "Compilando versão Pro"})
            hint = f"{user_message} {imported.get('prompt_hint', '')}"
            spec = self.projects.create_studio_site(studio_args, prompt_hint=hint)
            emit({"type": "preview_ready", "slug": spec["slug"], "name": spec["name"]})
            det_items = int(imported.get("detected_items") or 0)
            det_links = int(imported.get("detected_links") or 0)
            wa_found = studio_args.get("whatsapp") or ""
            return (
                f"Pronto! Li o link e criei uma versão profissional de **{spec['name']}** (`{spec['slug']}`) no **Super Studio Neural**!\n"
                f"**Extraído automaticamente:** {det_items} itens • {det_links} links"
                + (f" • WhatsApp `{wa_found}`" if wa_found else "")
                + "\n\nJá abri o Preview ao vivo pra você ver o antes vs depois!"
            )

        if tool == "prospect_pack":
            business = str(args.get("business") or args.get("name") or "").strip()
            detected = detect_skills_from_text(f"{user_message} {business}")
            niche_key = str(args.get("niche") or detected["niche"])
            if not business:
                business = _extract_brand_name_from_prompt(user_message, niche_key)
            client_name = str(args.get("client_name") or business).strip()
            price = str(args.get("price") or "R$ 297,00").strip()
            wa_num = str(args.get("whatsapp") or self._default_whatsapp()).strip()

            # 1) Cria o site/cardápio Demo completo para o prospect
            emit({"type": "status", "state": "working", "message": f"1/4 Criando demo exclusivo para {business}...", "step": "Pack: Site Demo"})
            demo_args: Dict[str, Any] = {
                "name": business,
                "niche": niche_key,
                "architecture": detected["architecture"],
                "art_style": detected["art_style"],
                "whatsapp": wa_num,
            }
            demo_args.update(_extract_colors_from_prompt(user_message))
            demo_spec = self.projects.create_studio_site(demo_args, prompt_hint=f"{business} {niche_key}")

            # 2) Publica o demo automaticamente no GitHub Pages se o GitHub já estiver conectado
            demo_url = ""
            gh_note = "*(Conecte o GitHub com `jarvis-github` para publicar automaticamente o link online!)*"
            try:
                gh = get_github_status()
                if gh.get("authenticated"):
                    emit({"type": "status", "state": "working", "message": f"2/4 Publicando demo de {business} no GitHub Pages...", "step": "Pack: GitHub Pages"})
                    pub = publish_to_github_pages(
                        self.projects,
                        slug=demo_spec["slug"],
                        on_step=lambda m: emit({"type": "status", "state": "working", "message": m, "step": "Pack: GitHub"}),
                    )
                    demo_url = pub.get("pages_url") or ""
                    if demo_url:
                        gh_note = f"**Demo online no ar:** {demo_url}"
                        emit({"type": "github_published", "slug": demo_spec["slug"], "pages_url": demo_url, "repo_url": pub.get("repo_url", "")})
            except Exception:
                gh_note = "*(Demo criado localmente — toque em Publicar no Preview para gerar o link online.)*"

            # 3) Gera a página de Proposta Comercial já apontando para o Demo
            emit({"type": "status", "state": "working", "message": f"3/4 Montando proposta comercial para {business}...", "step": "Pack: Proposta"})
            prop_spec = self.projects.create_studio_site({
                "name": f"Proposta {business}",
                "architecture": "proposta_comercial",
                "art_style": "luxo_editorial",
                "client_name": business,
                "price": price,
                "recurring": "Pagamento único • Sem mensalidade obrigatória",
                "deadline": "Entrega em até 24 horas",
                "demo_url": demo_url,
                "whatsapp": wa_num,
                "tagline": f"Proposta exclusiva preparada para {business} vender mais pelo WhatsApp.",
            }, prompt_hint=f"proposta {business}")

            # 4) Salva o prospect automaticamente no Mini-CRM
            emit({"type": "status", "state": "working", "message": "4/4 Registrando lead no Mini-CRM...", "step": "Pack: CRM"})
            self.memory.upsert_client(
                name=client_name,
                business=business,
                whatsapp=wa_num,
                project_slug=demo_spec["slug"],
                site_url=demo_url,
                price=price,
                status="lead",
                notes=f"Pack Prospecção: demo={demo_spec['slug']} | proposta={prop_spec['slug']}",
            )
            emit({"type": "memory_updated"})
            emit({"type": "preview_ready", "slug": demo_spec["slug"], "name": demo_spec["name"]})

            link_line = f"\n👉 Veja o modelo pronto aqui: {demo_url}" if demo_url else "\n👉 Me avisa aqui que já te mando o link do modelo pronto!"
            script_1 = (
                f"Olá! Tudo bem? Vi o trabalho da *{business}* e preparei uma demonstração exclusiva "
                f"de site/cardápio digital pra vocês receberem pedidos direto no WhatsApp sem pagar comissão.{link_line}\n"
                f"O que achou desse visual no celular?"
            )
            script_2 = (
                f"Oi, passando só pra saber se você conseguiu abrir o modelo da *{business}*! 😊\n"
                f"Se quiser, eu já coloco suas fotos, logo, preços reais e Pix automático e deixo tudo no ar hoje mesmo por apenas *{price}* (pagamento único)."
            )
            script_3 = (
                f"Última chamada da semana! 🔥 Ainda consigo liberar uma vaga hoje pra finalizar o site oficial da *{business}* "
                f"com QR Code de mesa pronto + link personalizado por *{price}*. Bora colocar no ar?"
            )
            return (
                f"🚀 **Pacote de Prospecção Completo criado para {business}!**\n\n"
                f"1. **Site Demo:** `{demo_spec['slug']}` (já aberto no Preview)\n"
                f"2. {gh_note}\n"
                f"3. **Página de Proposta:** `{prop_spec['slug']}` (valor `{price}`)\n"
                f"4. **Mini-CRM:** `{business}` salvo como *Lead*\n\n"
                f"---\n**📲 Script 1 — 1ª Abordagem:**\n```\n{script_1}\n```\n"
                f"**📲 Script 2 — Follow-up (48h):**\n```\n{script_2}\n```\n"
                f"**📲 Script 3 — Fechamento:**\n```\n{script_3}\n```"
            )

        if tool == "list_skills":
            cat = get_catalog_summary()
            return (
                "**Super Studio Neural (Fase 5) — Catálogo Multi-Skill:**\n"
                f"- **Arquiteturas ({len(cat['architectures'])}):** {', '.join(cat['architectures'])}\n"
                f"- **Nichos ({len(cat['niches'])}):** {', '.join(cat['niches'])}\n"
                f"- **Direções de Arte ({len(cat['art_styles'])}):** {', '.join(cat['art_styles'])}\n"
                f"- **Motores de Geometria CSS ({len(cat.get('design_engines', []))}):** {', '.join(cat.get('design_engines', []))}\n"
                f"- **Blocos disponíveis:** {len(cat['blocks'])} componentes responsivos."
            )

        return ""

    # ---- Chamada ao llama-server em Modo Ação JSON Garantido (Single + Multi-Ações) ----

    def _call_llm_json_action(
        self,
        intents: List[str],
        user_message: str,
        proj_list: List[Dict[str, Any]],
        ocr_text: str,
        recent: List[Dict[str, Any]],
    ) -> List[Dict[str, Any]]:
        """Pede ao Qwen 3.5 2B APENAS JSON estruturado (1 ação ou array actions)."""
        primary_intent = intents[0]
        intent_set: Set[str] = set(intents)

        sys_parts: List[str] = [ACTION_SYSTEM_HEADER]

        # Injeta os moldes diretamente no SYSTEM prompt (obediência máxima em 2B!)
        schemas = [TOOL_SCHEMAS[t] for t in intents if t in TOOL_SCHEMAS]
        if schemas:
            sys_parts.append("MOLDE JSON PERMITIDO:\n" + "\n".join(schemas))

        if len(intents) > 1:
            sys_parts.append(
                'MULTI-AÇÕES: Se o usuário pediu mais de uma ação nesta frase, retorne {"actions": [{"tool":..., "args":...}, ...]} na ordem correta.'
            )

        # Perfil (WhatsApp, nome da agência, etc.)
        profile = self.memory.get_profile()
        if profile:
            facts = "; ".join(f"{p['key']}={p['value']}" for p in profile[:6])
            sys_parts.append(f"PERFIL DO USUÁRIO: {facts}")

        # Skills e cores sugeridas para criação
        if "create_studio_site" in intent_set:
            suggested = detect_skills_from_text(user_message)
            colors = _extract_colors_from_prompt(user_message)
            color_txt = f", cores_detectadas={json.dumps(colors)}" if colors else ""
            sys_parts.append(
                f"SUGESTÃO DO STUDIO: architecture='{suggested['architecture']}', "
                f"niche='{suggested['niche']}', art_style='{suggested['art_style']}'{color_txt}.\n"
                "Se o usuário não informar itens específicos (e não houver OCR), omita 'items' para o Super Studio preencher com o cardápio completo do nicho."
            )

        # Projetos + Visão Raio-X da página (edição/estilo/clone/link/publicar/CRM/proposta)
        proj_intents = {
            "edit_studio_site", "undo_project", "configure_link", "clone_project",
            "publish_github", "open_preview", "create_proposal", "save_client",
            "save_custom_style", "apply_custom_style",
        }
        if proj_list and (intent_set & proj_intents):
            p_lines = [f"- slug='{p['slug']}': {p['name']} ({p['type']})" for p in proj_list[:5]]
            sys_parts.append("PROJETOS EXISTENTES:\n" + "\n".join(p_lines))

            if intent_set & {"edit_studio_site", "save_custom_style", "apply_custom_style"}:
                latest_slug = next((p["slug"] for p in proj_list if p["slug"] != "demo-preview"), proj_list[0]["slug"])
                xray = self.projects.get_xray_summary(latest_slug)
                if xray:
                    sys_parts.append(f"VISÃO RAIO-X DO PROJETO ATIVO:\n{xray}")

        if intent_set & {"save_custom_style", "apply_custom_style"}:
            styles = self.memory.list_custom_styles()
            if styles:
                st_names = ", ".join(st["name"] for st in styles[:8])
                sys_parts.append(f"ESTILOS SALVOS DO USUÁRIO: {st_names}")

        if intent_set & {"save_client", "list_clients", "create_proposal", "prospect_pack"}:
            clients = self.memory.list_clients()
            if clients:
                c_lines = [f"- {c['name']} ({c['business']}) R${c['price']:.0f} [{c['status']}]" for c in clients[:6]]
                sys_parts.append("CLIENTES NO CRM:\n" + "\n".join(c_lines))

        messages: List[Dict[str, str]] = [{"role": "system", "content": "\n\n".join(sys_parts)}]

        # Histórico curto APENAS para edição/continuação (criação nova vai 100% limpa sem contaminação!)
        if "edit_studio_site" in intent_set and recent:
            for m in recent[-2:]:
                messages.append({"role": m["role"], "content": m["content"][:280]})

        if ocr_text:
            user_content = (
                f"TEXTO EXTRAÍDO DE PRINTS/PDF (OCR):\n{ocr_text[:2400]}\n\n"
                f"PEDIDO DO USUÁRIO: {user_message}\n"
                "Retorne APENAS o JSON da ferramenta."
            )
            max_tokens = 1100
        else:
            user_content = f"PEDIDO DO USUÁRIO: {user_message}\nRetorne APENAS o JSON da ferramenta."
            max_tokens = 520 if (len(intents) > 1 or primary_intent == "create_studio_site") else 380

        messages.append({"role": "user", "content": user_content})

        base_body: Dict[str, Any] = {
            "model": self.model_name,
            "messages": messages,
            "chat_template_kwargs": {"enable_thinking": False},
            "cache_prompt": True,
            "temperature": 0.2,
            "max_tokens": max_tokens,
            "stop": ["```html", "<!DOCTYPE", "<html"],
            "stream": False,
        }

        def do_post(use_json_format: bool) -> str:
            body = dict(base_body)
            if use_json_format:
                body["response_format"] = {"type": "json_object"}
            req = urllib.request.Request(
                f"{self.llm_url}/v1/chat/completions",
                data=json.dumps(body).encode("utf-8"),
                headers={"Content-Type": "application/json"},
                method="POST",
            )
            with urllib.request.urlopen(req, timeout=140) as resp:
                data = json.loads(resp.read().decode("utf-8"))
                return data.get("choices", [{}])[0].get("message", {}).get("content", "")

        raw_out = ""
        try:
            raw_out = do_post(use_json_format=True)
        except urllib.error.HTTPError as exc:
            if exc.code in (400, 422):
                raw_out = do_post(use_json_format=False)
            else:
                raise

        valid_tools = set(TOOL_SCHEMAS.keys()) | {"create_site", "update_site"}
        parsed_actions = [a for a in self._extract_actions(raw_out, default_tool=primary_intent) if a.get("tool") in valid_tools]
        if parsed_actions:
            return parsed_actions

        fb = self._build_fallback_action(primary_intent, user_message)
        return [fb] if fb else []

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

        # 1. Fast-Path Instantâneo (0s) para comandos diretos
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

        # 2. Analisa intenção: Modo Ação (Super Studio / CRM / GitHub / Prospecção) vs Modo Conversa
        recent = self.memory.get_recent_messages(session_id, limit=4)
        recent_ids = [m["id"] for m in recent]
        proj_list = self.projects.list_projects()
        ocr_text = self.get_ocr_buffer_text()
        intents = self._detect_intents(user_message, has_ocr=bool(ocr_text), has_projects=bool(proj_list))

        self.memory.add_message(session_id, "user", user_message)

        # ---- CAMINHO A: MODO AÇÃO JSON GARANTIDO (SINGLE + MULTI-AÇÕES, NUNCA VAZA HTML!) ----
        if intents:
            emit({
                "type": "status",
                "state": "thinking",
                "message": "Analisando pedido com Visão Raio-X no Super Studio Neural...",
                "step": f"{self.model_name} → Super Studio",
            })
            try:
                actions = self._call_llm_json_action(intents, user_message, proj_list, ocr_text, recent)
            except urllib.error.URLError:
                raise
            except Exception:
                fb = self._build_fallback_action(intents[0], user_message)
                actions = [fb] if fb else []

            if not actions:
                fb = self._build_fallback_action(intents[0], user_message)
                actions = [fb] if fb else []

            if actions:
                replies: List[str] = []
                total_acts = len(actions)
                for idx, act in enumerate(actions, start=1):
                    if total_acts > 1:
                        emit({
                            "type": "status",
                            "state": "working",
                            "message": f"Executando etapa {idx}/{total_acts}...",
                            "step": f"Multi-Ação {idx}/{total_acts}",
                        })
                    try:
                        r = self._execute_action(act, user_message, emit)
                        if r:
                            replies.append(r)
                    except Exception as exc:
                        replies.append(f"⚠️ Erro na etapa {idx} (`{act.get('tool', '?')}`): {exc}")
                combined = "\n\n---\n\n".join(replies) if len(replies) > 1 else (replies[0] if replies else "")
                if combined:
                    emit({"type": "token", "content": combined})
                    self.memory.add_message(session_id, "assistant", combined)
                    self._schedule_auto_summary(session_id)
                emit({"type": "done"})
                return

        # ---- CAMINHO B: MODO CONVERSA LEVE (com blindagem anti-HTML) ----
        emit({
            "type": "status",
            "state": "working",
            "message": f"Conversando com {self.model_name}...",
            "step": f"{self.model_name} Turbo",
        })

        ctx_parts: List[str] = []
        profile = self.memory.get_profile()
        if profile:
            ctx_parts.append("PERFIL: " + "; ".join(f"{p['key']}={p['value']}" for p in profile[:6]))
        summary = self.memory.get_latest_summary(session_id)
        if summary and summary.get("summary"):
            ctx_parts.append("RESUMO: " + summary["summary"][:320])
        long_term = self.memory.search_long_term(user_message, exclude_ids=recent_ids, limit=2)
        if long_term:
            ctx_parts.append(
                "MEMÓRIA: " + " | ".join(f"[{m['role']}]: {m['content'].replace(chr(10), ' ')[:100]}" for m in long_term)
            )

        messages: List[Dict[str, str]] = [{"role": "system", "content": CHAT_SYSTEM_PROMPT}]
        for m in recent:
            messages.append({"role": m["role"], "content": m["content"]})

        if ctx_parts:
            messages.append({"role": "user", "content": f"[MEMÓRIA]\n" + "\n".join(ctx_parts) + f"\n[/MEMÓRIA]\n\n{user_message}"})
        else:
            messages.append({"role": "user", "content": user_message})

        payload = json.dumps({
            "model": self.model_name,
            "messages": messages,
            "chat_template_kwargs": {"enable_thinking": False},
            "cache_prompt": True,
            "temperature": 0.55,
            "max_tokens": 420,
            "stop": ["```html", "<!DOCTYPE", "<!doctype", "<html"],
            "stream": True,
        }).encode("utf-8")

        req = urllib.request.Request(
            f"{self.llm_url}/v1/chat/completions",
            data=payload,
            headers={"Content-Type": "application/json"},
            method="POST",
        )

        full_raw: List[str] = []
        pending_buf = ""
        in_think_block = False
        html_intercepted = False

        with urllib.request.urlopen(req, timeout=140) as resp:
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
                pending_buf += token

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
                        emit({"type": "token", "content": before_t})
                    if "</think>" in after_t:
                        pending_buf = after_t.split("</think>", 1)[1].lstrip()
                    else:
                        pending_buf = ""
                        in_think_block = True
                    continue

                # Blindagem: se a IA tentar vazar código HTML no chat, intercepta e redireciona pro Studio!
                if self._looks_like_raw_html(pending_buf):
                    html_intercepted = True
                    break

                if len(pending_buf) > 20:
                    flush = pending_buf[:-16]
                    pending_buf = pending_buf[-16:]
                    emit({"type": "token", "content": flush})

        if html_intercepted or self._looks_like_raw_html("".join(full_raw)):
            fallback = self._build_fallback_action("create_studio_site", user_message)
            if fallback:
                reply = self._execute_action(fallback, user_message, emit)
                emit({"type": "replace_text", "content": reply})
                self.memory.add_message(session_id, "assistant", reply)
                emit({"type": "done"})
                return

        if pending_buf and not in_think_block:
            emit({"type": "token", "content": pending_buf})

        final_reply = self._strip_think_tags("".join(full_raw))
        if final_reply:
            self.memory.add_message(session_id, "assistant", final_reply)
            self._schedule_auto_summary(session_id)

        emit({"type": "done"})
