#!/usr/bin/env python3
"""
J.A.R.V.I.S. Super Studio Neural - Compilador & Auto-Validador de Sites (Fase 5)
- Compila qualquer Blueprint JSON em HTML5/CSS3/JS puro responsivo (320px a 4K)
- Autocrítica Visual Automática: remove blocos inválidos/vazios, normaliza preços/WhatsApp/contraste
- Personalidades Geométricas (body.engine-*), Alternador Claro/Escuro pro visitante
- Suporte a Área VIP com Senha (pin_code) e Navegação Multi-Abas SPA (multi_tab)
"""

import html
import io
import json
import re
import zipfile
from pathlib import Path
from typing import Any, Dict, List, Tuple

from studio.design_system import render_base_css, render_seo_head, render_theme_toggle, resolve_theme
from studio.effects import render_background_layer, render_motion_and_sound


def clean_phone(phone: Any) -> str:
    digits = re.sub(r"\D+", "", str(phone or ""))
    if digits and not digits.startswith("55") and len(digits) in (10, 11):
        digits = "55" + digits
    return digits


def normalize_price(raw_price: Any) -> str:
    if raw_price is None:
        return ""
    s = str(raw_price).strip()
    if not s:
        return ""
    if "r$" in s.lower() or "grátis" in s.lower() or "gratis" in s.lower() or "consulte" in s.lower():
        return s
    m = re.match(r"^(\d+)(?:[.,](\d{1,2}))?$", s)
    if m:
        reais = m.group(1)
        centavos = (m.group(2) or "00").ljust(2, "0")[:2]
        return f"R$ {reais},{centavos}"
    return s


def validate_and_normalize_blueprint(spec: Dict[str, Any]) -> Tuple[Dict[str, Any], List[str]]:
    """Auto-Validador & Autocrítica de qualidade: normaliza preços, WhatsApp e limpa seções inválidas."""
    from studio.blocks import ALL_BLOCKS

    warnings: List[str] = []
    bp = dict(spec or {})

    bp["name"] = str(bp.get("name") or "Meu Projeto").strip()
    bp["type"] = str(bp.get("type") or "cardapio").strip().lower()
    bp["art_style"] = str(bp.get("art_style") or "food_vibrante").strip().lower()
    bp["whatsapp"] = clean_phone(bp.get("whatsapp"))
    bp["tagline"] = str(bp.get("tagline") or "").strip()
    bp["description"] = str(bp.get("description") or "").strip()

    if isinstance(bp.get("items"), list):
        for idx, it in enumerate(bp["items"]):
            if not isinstance(it, dict):
                continue
            it["name"] = str(it.get("name") or f"Item {idx + 1}").strip()
            it["desc"] = str(it.get("desc") or it.get("description") or "").strip()
            if it.get("price"):
                it["price"] = normalize_price(it["price"])
            it["category"] = str(it.get("category") or "Destaques").strip()
            it["subcategory"] = str(it.get("subcategory") or "").strip()

    raw_sections = bp.get("sections")
    clean_sections: List[Dict[str, Any]] = []
    if isinstance(raw_sections, list):
        for sec in raw_sections:
            if not isinstance(sec, dict):
                continue
            btype = str(sec.get("block") or "").strip().lower()
            if not btype or btype not in ALL_BLOCKS:
                warnings.append(f"Bloco desconhecido removido automaticamente: {btype}")
                continue
            data = sec.get("data") if isinstance(sec.get("data"), dict) else {}
            sec["block"] = btype
            sec["data"] = data

            if btype == "menu_pro":
                items = data.get("items")
                if not items and bp.get("items"):
                    data["items"] = bp["items"]
                if isinstance(data.get("items"), list):
                    for idx, it in enumerate(data["items"]):
                        if isinstance(it, dict):
                            it["name"] = str(it.get("name") or f"Item {idx + 1}").strip()
                            it["desc"] = str(it.get("desc") or it.get("description") or "").strip()
                            it["price"] = normalize_price(it.get("price") or "R$ 24,90")
                            it["category"] = str(it.get("category") or "Cardápio").strip()
                            it["subcategory"] = str(it.get("subcategory") or "").strip()
                            for opt_key in ("variants", "addons"):
                                if isinstance(it.get(opt_key), list):
                                    for opt in it[opt_key]:
                                        if isinstance(opt, dict) and opt.get("price") is not None:
                                            opt["price_str"] = normalize_price(opt["price"])
            clean_sections.append(sec)

    bp["sections"] = clean_sections

    seo = dict(bp.get("seo") or {})
    seo.setdefault("title", bp["name"])
    seo.setdefault("description", bp["tagline"] or bp["description"] or f"{bp['name']} — Site oficial")
    bp["seo"] = seo

    link = dict(bp.get("link") or {})
    link.setdefault("repo_name", bp.get("slug") or "")
    bp["link"] = link

    if not bp["whatsapp"]:
        warnings.append("WhatsApp não informado (botões abrirão link genérico do WhatsApp).")

    return bp, warnings


def _render_pin_gate(pin_code: str, brand: str) -> Tuple[str, str, str]:
    pin_js = json.dumps(str(pin_code).strip()).replace("</", "<\\/")
    g_html = f"""
<div class="pin-gate-overlay" id="studioPinGate">
  <form class="s-card pin-gate-card" id="studioPinForm">
    <span class="tag-pill">🔒 Acesso Exclusivo VIP</span>
    <h2>{html.escape(brand)}</h2>
    <p style="color:var(--muted);font-size:13.5px;">Digite a senha de acesso para visualizar este conteúdo.</p>
    <input type="password" id="studioPinInput" placeholder="Digite a senha / PIN" required autocomplete="off" />
    <small id="studioPinErr" style="color:#f87171;" hidden>Senha incorreta. Tente novamente.</small>
    <button type="submit" class="btn btn-primary full-w">🔓 Liberar Acesso</button>
  </form>
</div>"""
    g_css = """
.pin-gate-overlay {
  position: fixed; inset: 0; z-index: 9990; background: var(--bg);
  display: grid; place-items: center; padding: 20px;
}
.pin-gate-overlay.unlocked { display: none; }
.pin-gate-card { max-width: 380px; width: 100%; text-align: center; display: flex; flex-direction: column; gap: 12px; }
.pin-gate-card input { padding: 12px 14px; border-radius: 12px; border: 1px solid var(--border-strong); background: var(--bg); color: var(--text); font-size: 15px; text-align: center; letter-spacing: 3px; }
"""
    g_js = f"""
(function initPinGate() {{
  const gate = document.getElementById("studioPinGate");
  const form = document.getElementById("studioPinForm");
  if (!gate || !form) return;
  const expected = {pin_js};
  const key = "studio_pin_ok_" + location.pathname;
  if (sessionStorage.getItem(key) === expected) {{ gate.classList.add("unlocked"); return; }}
  form.addEventListener("submit", (e) => {{
    e.preventDefault();
    const val = document.getElementById("studioPinInput").value.trim();
    if (val === expected) {{
      sessionStorage.setItem(key, expected);
      gate.classList.add("unlocked");
      if (window.studioSound) window.studioSound("success");
    }} else {{
      document.getElementById("studioPinErr").hidden = false;
    }}
  }});
}})();
"""
    return g_html, g_css, g_js


def _render_multitab_spa(sections: List[Dict[str, Any]]) -> Tuple[str, str, str]:
    label_map = {
        "menu_pro": "Cardápio",
        "build_your_own": "Monte o Seu",
        "catalog_filter_compare": "Catálogo",
        "services_grid": "Serviços",
        "bento_grid": "Diferenciais",
        "pricing_table": "Planos",
        "gallery_portfolio": "Portfólio",
        "gallery_lightbox_video": "Galeria",
        "blog_articles": "Artigos",
        "timeline_story": "História",
        "about_story": "Sobre",
        "testimonials": "Avaliações",
        "google_reviews": "Google",
        "booking_whatsapp": "Agendar",
        "booking_pro": "Agenda",
        "interactive_quiz": "Diagnóstico",
        "live_calculator": "Simulador",
        "discount_wheel": "Roleta",
        "before_after": "Antes/Depois",
        "faq_accordion": "Dúvidas",
        "location_hours": "Contato",
        "receipt_builder": "Orçamento",
        "job_triage_form": "Vagas",
    }
    tabs = []
    for idx, sec in enumerate(sections):
        b = str(sec.get("block") or "")
        if b.startswith("hero_") or b == "social_proof_toast":
            continue
        lbl = label_map.get(b, b.replace("_", " ").title())
        tabs.append((idx, lbl))
    if len(tabs) < 2:
        return "", "", ""

    btns = ['<button type="button" class="mtab-btn active" data-mtab="all">🏠 Tudo</button>'] + [
        f'<button type="button" class="mtab-btn" data-mtab="{idx}">{html.escape(lbl)}</button>'
        for idx, lbl in tabs[:7]
    ]
    t_html = f'<div class="container mtab-bar-wrap"><div class="mtab-bar" id="studioMultiTabBar">{"".join(btns)}</div></div>'
    t_css = """
.mtab-bar-wrap { position: sticky; top: 68px; z-index: 44; padding-top: 10px; }
.mtab-bar {
  display: flex; gap: 8px; overflow-x: auto; padding: 8px 10px; border-radius: 16px;
  background: color-mix(in srgb, var(--surface) 88%, transparent); backdrop-filter: blur(14px);
  border: 1px solid var(--border-strong); scrollbar-width: none;
}
.mtab-bar::-webkit-scrollbar { display: none; }
.mtab-btn {
  flex: 0 0 auto; padding: 8px 14px; border-radius: 11px; border: 1px solid transparent;
  background: transparent; color: var(--muted); font-size: 13px; font-weight: 700; cursor: pointer;
}
.mtab-btn.active { background: var(--primary); color: var(--on-primary); }
.studio-sec-slot.tab-hidden { display: none !important; }
"""
    t_js = """
(function initMultiTabSpa() {
  const bar = document.getElementById("studioMultiTabBar");
  if (!bar) return;
  const slots = document.querySelectorAll(".studio-sec-slot[data-sec-idx]");
  bar.addEventListener("click", (e) => {
    const btn = e.target.closest("[data-mtab]");
    if (!btn) return;
    const target = btn.dataset.mtab;
    bar.querySelectorAll(".mtab-btn").forEach((b) => b.classList.toggle("active", b === btn));
    slots.forEach((slot) => {
      const idx = slot.dataset.secIdx;
      const isHero = slot.dataset.isHero === "1";
      if (target === "all") slot.classList.remove("tab-hidden");
      else slot.classList.toggle("tab-hidden", !isHero && idx !== target);
    });
    window.scrollTo({ top: 0, behavior: "smooth" });
  });
})();
"""
    return t_html, t_css, t_js


def compile_blueprint_to_html(spec: Dict[str, Any]) -> Tuple[str, Dict[str, Any], List[str]]:
    """Compila um Blueprint completo em um único arquivo HTML5/CSS3/JS responsivo e polido."""
    from studio.blocks import render_block, render_floating_whatsapp, render_footer, render_navigation

    bp, warnings = validate_and_normalize_blueprint(spec)
    theme = resolve_theme(bp.get("theme") or {}, art_style=bp.get("art_style", "food_vibrante"))

    bg_html, bg_css, bg_js = render_background_layer(theme)
    motion_css, motion_js = render_motion_and_sound(theme)
    base_css = render_base_css(theme)
    seo_head = render_seo_head(bp, theme)

    css_parts: List[str] = [base_css, bg_css, motion_css]
    js_parts: List[str] = [bg_js, motion_js]
    html_parts: List[str] = []

    has_menu_cart = any(
        isinstance(s, dict) and s.get("block") == "menu_pro"
        for s in bp.get("sections", [])
    )

    # 1. Navegação
    nav_cfg = bp.get("navigation") or {}
    if nav_cfg.get("enabled", True):
        n_html, n_css, n_js = render_navigation(nav_cfg, bp, theme)
        if n_html:
            html_parts.append(n_html)
        if n_css:
            css_parts.append(n_css)
        if n_js:
            js_parts.append(n_js)

    # 1.5 Multi-Abas SPA (se ativado)
    multi_tab = bool(bp.get("multi_tab", False))
    if multi_tab:
        mt_html, mt_css, mt_js = _render_multitab_spa(bp.get("sections", []))
        if mt_html:
            html_parts.append(mt_html)
            css_parts.append(mt_css)
            js_parts.append(mt_js)

    # 2. Seções na ordem exata do Blueprint
    seen_css_keys = set()
    seen_js_keys = set()

    for idx, sec in enumerate(bp.get("sections", [])):
        if not isinstance(sec, dict):
            continue
        block_id = sec.get("block")
        data = sec.get("data") or {}
        if not block_id:
            continue
        b_html, b_css, b_js, css_key, js_key = render_block(block_id, data, bp, theme, section_index=idx)
        if b_html:
            if multi_tab and block_id != "social_proof_toast":
                is_hero = "1" if str(block_id).startswith("hero_") else "0"
                html_parts.append(f'<div class="studio-sec-slot" data-sec-idx="{idx}" data-is-hero="{is_hero}">{b_html}</div>')
            else:
                html_parts.append(b_html)
        if b_css and css_key not in seen_css_keys:
            seen_css_keys.add(css_key)
            css_parts.append(b_css)
        if b_js and js_key not in seen_js_keys:
            seen_js_keys.add(js_key)
            js_parts.append(b_js)

    # 3. Rodapé
    footer_cfg = bp.get("footer") or {}
    if footer_cfg.get("enabled", True):
        f_html, f_css, f_js = render_footer(footer_cfg, bp, theme, has_menu_cart=has_menu_cart)
        if f_html:
            html_parts.append(f_html)
        if f_css:
            css_parts.append(f_css)
        if f_js:
            js_parts.append(f_js)

    # 4. Botão flutuante WhatsApp (em sites que não têm barra de carrinho fixa)
    if bp.get("floating_whatsapp", not has_menu_cart) and not has_menu_cart:
        w_html, w_css = render_floating_whatsapp(bp, theme)
        if w_html:
            html_parts.append(w_html)
        if w_css:
            css_parts.append(w_css)

    # 5. Botão discreto Claro/Escuro para o visitante
    tg_html, tg_js = render_theme_toggle(theme)
    if tg_html:
        html_parts.append(tg_html)
        js_parts.append(tg_js)

    # 6. Área VIP com Senha (PIN Gate)
    pin_code = str(bp.get("pin_code") or "").strip()
    if pin_code:
        pg_html, pg_css, pg_js = _render_pin_gate(pin_code, bp["name"])
        html_parts.insert(0, pg_html)
        css_parts.append(pg_css)
        js_parts.append(pg_js)

    full_css = "\n".join(c for c in css_parts if c)
    full_body = "\n".join(h for h in html_parts if h)
    full_js = "\n".join(j for j in js_parts if j)
    engine_cls = f' class="engine-{theme["design_engine"]}"' if theme.get("design_engine") and theme["design_engine"] != "default" else ""

    document = f"""<!DOCTYPE html>
<html lang="pt-BR">
<head>
{seo_head}
  <style>
{full_css}
  </style>
</head>
<body{engine_cls}>
  {bg_html}
  <div class="page-content">
{full_body}
  </div>
  <script>
{full_js}
  </script>
</body>
</html>
"""
    return document, bp, warnings


def build_project_zip_bytes(project_dir: Path) -> bytes:
    """Empacota a pasta do projeto (incluindo assets/) em .zip na memória para envio rápido ao cliente."""
    buf = io.BytesIO()
    with zipfile.ZipFile(buf, "w", compression=zipfile.ZIP_DEFLATED) as zf:
        for file_path in sorted(project_dir.rglob("*")):
            if (
                file_path.is_file()
                and ".git" not in file_path.parts
                and ".history" not in file_path.parts
                and file_path.name != ".jarvis_write_test"
            ):
                arcname = f"{project_dir.name}/{file_path.relative_to(project_dir)}"
                zf.write(file_path, arcname)
    return buf.getvalue()
