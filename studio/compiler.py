#!/usr/bin/env python3
"""
J.A.R.V.I.S. Super Studio - Compilador & Auto-Validador de Sites
Monta qualquer site/cardápio/landing/dashboard a partir de um Blueprint JSON,
executa auto-validação de qualidade (preços, WhatsApp, contraste, fallbacks)
e gera HTML único responsivo pronto para Preview ao Vivo, ZIP e GitHub Pages.
"""

import io
import re
import zipfile
from pathlib import Path
from typing import Any, Dict, List, Tuple

from studio.design_system import render_base_css, render_seo_head, resolve_theme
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
    """Auto-Validador de qualidade: normaliza preços, WhatsApp, seções e garante zero campos quebrados."""
    warnings: List[str] = []
    bp = dict(spec or {})

    bp["name"] = str(bp.get("name") or "Meu Projeto").strip()
    bp["type"] = str(bp.get("type") or "cardapio").strip().lower()
    bp["art_style"] = str(bp.get("art_style") or "food_vibrante").strip().lower()
    bp["whatsapp"] = clean_phone(bp.get("whatsapp"))
    bp["tagline"] = str(bp.get("tagline") or "").strip()
    bp["description"] = str(bp.get("description") or "").strip()

    # Normaliza itens de cardápio/catálogo (tanto na raiz quanto dentro de seções menu_pro)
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

    # Normaliza seções
    sections = bp.get("sections")
    if not isinstance(sections, list):
        sections = []

    for sec in sections:
        if not isinstance(sec, dict):
            continue
        btype = str(sec.get("block") or "").strip().lower()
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

    bp["sections"] = sections

    # SEO & Link defaults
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


def compile_blueprint_to_html(spec: Dict[str, Any]) -> Tuple[str, Dict[str, Any], List[str]]:
    """Compila um Blueprint completo em um único arquivo HTML5/CSS3/JS responsivo e polido."""
    # Importação tardia para evitar dependências circulares enquanto carrega os blocos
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

    full_css = "\n".join(c for c in css_parts if c)
    full_body = "\n".join(h for h in html_parts if h)
    full_js = "\n".join(j for j in js_parts if j)

    document = f"""<!DOCTYPE html>
<html lang="pt-BR">
<head>
{seo_head}
  <style>
{full_css}
  </style>
</head>
<body>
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
