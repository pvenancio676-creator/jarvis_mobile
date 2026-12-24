#!/usr/bin/env python3
"""
J.A.R.V.I.S. Mobile - Gerenciador de Projetos & Ficha Técnica (jarvis_project.json)
Salva os projetos em /sdcard/JarvisProjetos (ou ./projects como fallback)
e mantém ficha técnica completa para edições rápidas e publicação no GitHub Pages.
"""

import html
import json
import os
import re
import unicodedata
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Dict, List, Optional

BASE_DIR = Path(__file__).resolve().parent.parent
META_FILENAME = "jarvis_project.json"


def utc_now() -> str:
    return datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M:%S")


def resolve_projects_dir() -> Path:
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


def slugify(text: str) -> str:
    norm = unicodedata.normalize("NFKD", text or "").encode("ascii", "ignore").decode("ascii")
    slug = re.sub(r"[^a-zA-Z0-9]+", "-", norm.lower()).strip("-")
    return slug[:48] or "meu-projeto"


def sanitize_color(color: Optional[str], default: str) -> str:
    if not color:
        return default
    c = str(color).strip()
    if re.match(r"^#[0-9a-fA-F]{3,8}$", c):
        return c
    named = {
        "laranja": "#f97316",
        "vermelho": "#ef4444",
        "azul": "#3b82f6",
        "ciano": "#06b6d4",
        "verde": "#10b981",
        "roxo": "#8b5cf6",
        "rosa": "#ec4899",
        "amarelo": "#eab308",
        "dourado": "#f59e0b",
        "preto": "#090d16",
        "branco": "#f8fafc",
        "escuro": "#0b0f19",
        "claro": "#f8fafc",
    }
    return named.get(c.lower(), default)


def clean_phone(phone: Optional[str]) -> str:
    digits = re.sub(r"\D+", "", str(phone or ""))
    if digits and not digits.startswith("55") and len(digits) in (10, 11):
        digits = "55" + digits
    return digits


def render_project_html(spec: Dict[str, Any]) -> str:
    """Renderiza um site ou cardápio digital responsivo, bonito e interativo a partir da ficha técnica."""
    name = html.escape(str(spec.get("name") or "Meu Projeto"))
    project_type = str(spec.get("type") or "cardapio").lower()
    tagline = html.escape(str(spec.get("tagline") or "Qualidade, rapidez e atendimento direto pelo WhatsApp."))
    description = html.escape(str(spec.get("description") or ""))
    theme = spec.get("theme") or {}
    primary = sanitize_color(theme.get("primary_color"), "#f97316" if project_type == "cardapio" else "#00c6ff")
    mode = str(theme.get("mode") or "dark").lower()
    bg_color = sanitize_color(theme.get("bg_color"), "#0b0f19" if mode != "light" else "#f8fafc")
    surface = "#131b2e" if mode != "light" else "#ffffff"
    text_main = "#f8fafc" if mode != "light" else "#0f172a"
    text_muted = "#94a3b8" if mode != "light" else "#475569"
    border_col = "rgba(255,255,255,0.1)" if mode != "light" else "rgba(15,23,42,0.1)"

    whatsapp = clean_phone(spec.get("whatsapp"))
    cta_text = html.escape(str(spec.get("cta_text") or ("Fazer Pedido no WhatsApp" if project_type == "cardapio" else "Falar no WhatsApp")))
    items = spec.get("items") or []

    if project_type == "cardapio":
        if not items:
            items = [
                {"name": "Clássico da Casa", "desc": "Receita especial preparada na hora com ingredientes selecionados.", "price": "R$ 29,90", "category": "Destaques"},
                {"name": "Combo Especial", "desc": "Acompanha porção crocante e bebida gelada.", "price": "R$ 42,90", "category": "Combos"},
                {"name": "Refrigerante Lata", "desc": "350ml bem gelado.", "price": "R$ 7,00", "category": "Bebidas"},
            ]

        cards_html = []
        for idx, item in enumerate(items):
            iname = html.escape(str(item.get("name") or f"Item {idx + 1}"))
            idesc = html.escape(str(item.get("desc") or item.get("description") or ""))
            iprice = html.escape(str(item.get("price") or "Consulte"))
            icat = html.escape(str(item.get("category") or "Cardápio"))
            cards_html.append(f"""
            <article class="item-card" data-name="{iname}" data-price="{iprice}">
              <div class="item-top">
                <span class="item-cat">{icat}</span>
                <span class="item-price">{iprice}</span>
              </div>
              <h3>{iname}</h3>
              <p>{idesc}</p>
              <button class="add-btn" onclick="toggleCart(this)">+ Adicionar ao pedido</button>
            </article>""")

        items_markup = "\n".join(cards_html)
        wa_js = json.dumps(whatsapp)
        name_js = json.dumps(str(spec.get("name") or "Loja"))

        return f"""<!DOCTYPE html>
<html lang="pt-BR">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>{name} • Cardápio Digital</title>
  <style>
    :root {{
      --primary: {primary};
      --bg: {bg_color};
      --surface: {surface};
      --text: {text_main};
      --muted: {text_muted};
      --border: {border_col};
    }}
    * {{ box-sizing: border-box; margin: 0; padding: 0; }}
    body {{
      background: var(--bg);
      color: var(--text);
      font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, Inter, sans-serif;
      line-height: 1.5;
      padding-bottom: 100px;
    }}
    .hero {{
      padding: 44px 20px 32px;
      text-align: center;
      background: radial-gradient(circle at top, color-mix(in srgb, var(--primary) 26%, transparent), transparent 68%);
      border-bottom: 1px solid var(--border);
    }}
    .badge {{
      display: inline-block;
      padding: 5px 14px;
      border-radius: 999px;
      font-size: 11px;
      font-weight: 700;
      letter-spacing: 1.4px;
      text-transform: uppercase;
      color: var(--primary);
      background: color-mix(in srgb, var(--primary) 15%, transparent);
      border: 1px solid color-mix(in srgb, var(--primary) 40%, transparent);
      margin-bottom: 12px;
    }}
    .hero h1 {{ font-size: clamp(26px, 6vw, 40px); font-weight: 800; margin-bottom: 8px; }}
    .hero p {{ color: var(--muted); max-width: 520px; margin: 0 auto; font-size: 15px; }}
    .container {{ max-width: 820px; margin: 0 auto; padding: 24px 16px; }}
    .section-title {{
      font-size: 13px;
      letter-spacing: 1.5px;
      text-transform: uppercase;
      color: var(--primary);
      font-weight: 700;
      margin-bottom: 14px;
    }}
    .grid {{
      display: grid;
      grid-template-columns: repeat(auto-fill, minmax(260px, 1fr));
      gap: 14px;
    }}
    .item-card {{
      background: var(--surface);
      border: 1px solid var(--border);
      border-radius: 18px;
      padding: 18px;
      display: flex;
      flex-direction: column;
      gap: 8px;
      transition: transform 0.2s ease, border-color 0.2s ease;
    }}
    .item-card:hover {{ transform: translateY(-3px); border-color: var(--primary); }}
    .item-top {{ display: flex; justify-content: space-between; align-items: center; gap: 8px; }}
    .item-cat {{ font-size: 11px; color: var(--muted); text-transform: uppercase; letter-spacing: 1px; }}
    .item-price {{ font-size: 16px; font-weight: 800; color: var(--primary); }}
    .item-card h3 {{ font-size: 17px; font-weight: 700; }}
    .item-card p {{ font-size: 13.5px; color: var(--muted); flex: 1; }}
    .add-btn {{
      margin-top: 8px;
      width: 100%;
      padding: 10px 14px;
      border-radius: 12px;
      border: 1px solid color-mix(in srgb, var(--primary) 45%, transparent);
      background: color-mix(in srgb, var(--primary) 12%, transparent);
      color: var(--text);
      font-weight: 600;
      font-size: 13.5px;
      cursor: pointer;
      transition: all 0.2s ease;
    }}
    .add-btn.added {{
      background: var(--primary);
      color: #ffffff;
      border-color: var(--primary);
    }}
    .cart-bar {{
      position: fixed;
      left: 16px;
      right: 16px;
      bottom: 16px;
      max-width: 788px;
      margin: 0 auto;
      background: var(--primary);
      color: #ffffff;
      border-radius: 16px;
      padding: 14px 18px;
      display: flex;
      align-items: center;
      justify-content: space-between;
      gap: 12px;
      box-shadow: 0 12px 32px rgba(0,0,0,0.4);
      cursor: pointer;
      border: none;
      font-family: inherit;
      font-size: 15px;
      font-weight: 700;
    }}
    .cart-count {{
      background: rgba(0,0,0,0.22);
      padding: 4px 10px;
      border-radius: 999px;
      font-size: 13px;
    }}
  </style>
</head>
<body>
  <header class="hero">
    <span class="badge">Cardápio Digital</span>
    <h1>{name}</h1>
    <p>{tagline}</p>
  </header>

  <main class="container">
    <div class="section-title">Nosso Cardápio</div>
    <section class="grid">
      {items_markup}
    </section>
  </main>

  <button class="cart-bar" id="cartBar" onclick="sendOrder()">
    <span id="cartLabel">{cta_text}</span>
    <span class="cart-count" id="cartCount">0 itens</span>
  </button>

  <script>
    const WHATSAPP = {wa_js};
    const STORE_NAME = {name_js};
    const selected = [];

    function toggleCart(btn) {{
      const card = btn.closest(".item-card");
      const name = card.dataset.name;
      const price = card.dataset.price;
      const idx = selected.findIndex((i) => i.name === name);
      if (idx >= 0) {{
        selected.splice(idx, 1);
        btn.classList.remove("added");
        btn.textContent = "+ Adicionar ao pedido";
      }} else {{
        selected.push({{ name, price }});
        btn.classList.add("added");
        btn.textContent = "✓ No pedido (toque para remover)";
      }}
      document.getElementById("cartCount").textContent =
        selected.length === 1 ? "1 item" : `${{selected.length}} itens`;
    }}

    function sendOrder() {{
      const lines = selected.length
        ? selected.map((i) => `- ${{i.name}} (${{i.price}})`).join("\\n")
        : "Gostaria de fazer um pedido!";
      const msg = encodeURIComponent(`Olá ${{STORE_NAME}}! Meu pedido:\\n${{lines}}`);
      const url = WHATSAPP
        ? `https://wa.me/${{WHATSAPP}}?text=${{msg}}`
        : `https://wa.me/?text=${{msg}}`;
      window.open(url, "_blank");
    }}
  </script>
</body>
</html>
"""

    # Modo Landing Page / Site institucional
    if not items:
        items = [
            {"name": "Atendimento Ágil", "desc": "Suporte rápido e direto pelo WhatsApp para tirar suas dúvidas."},
            {"name": "Qualidade Garantida", "desc": "Soluções pensadas nos detalhes para gerar resultado real."},
            {"name": "Sob Medida", "desc": "Personalizamos cada detalhe de acordo com o seu objetivo."},
        ]

    features_html = []
    for idx, item in enumerate(items):
        iname = html.escape(str(item.get("name") or f"Destaque {idx + 1}"))
        idesc = html.escape(str(item.get("desc") or item.get("description") or ""))
        iprice = html.escape(str(item.get("price") or ""))
        price_badge = f'<span class="price-tag">{iprice}</span>' if iprice else ""
        features_html.append(f"""
        <div class="feature-card">
          <div class="feature-head">
            <h3>{iname}</h3>
            {price_badge}
          </div>
          <p>{idesc}</p>
        </div>""")

    wa_link = f"https://wa.me/{whatsapp}" if whatsapp else "#contato"
    features_markup = "\n".join(features_html)

    return f"""<!DOCTYPE html>
<html lang="pt-BR">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>{name}</title>
  <style>
    :root {{
      --primary: {primary};
      --bg: {bg_color};
      --surface: {surface};
      --text: {text_main};
      --muted: {text_muted};
      --border: {border_col};
    }}
    * {{ box-sizing: border-box; margin: 0; padding: 0; }}
    body {{
      background: var(--bg);
      color: var(--text);
      font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, Inter, sans-serif;
      line-height: 1.6;
    }}
    .hero {{
      padding: 64px 20px 52px;
      text-align: center;
      background: radial-gradient(circle at top, color-mix(in srgb, var(--primary) 28%, transparent), transparent 65%);
      border-bottom: 1px solid var(--border);
    }}
    .hero h1 {{ font-size: clamp(30px, 7vw, 48px); font-weight: 800; margin-bottom: 12px; }}
    .hero p {{ color: var(--muted); max-width: 580px; margin: 0 auto 24px; font-size: 16px; }}
    .cta {{
      display: inline-block;
      padding: 14px 28px;
      border-radius: 999px;
      background: var(--primary);
      color: #ffffff;
      text-decoration: none;
      font-weight: 700;
      font-size: 15px;
      box-shadow: 0 10px 28px color-mix(in srgb, var(--primary) 38%, transparent);
    }}
    .container {{ max-width: 920px; margin: 0 auto; padding: 40px 18px; }}
    .grid {{
      display: grid;
      grid-template-columns: repeat(auto-fit, minmax(240px, 1fr));
      gap: 16px;
    }}
    .feature-card {{
      background: var(--surface);
      border: 1px solid var(--border);
      border-radius: 18px;
      padding: 22px;
    }}
    .feature-head {{ display: flex; justify-content: space-between; align-items: center; gap: 8px; margin-bottom: 8px; }}
    .price-tag {{ color: var(--primary); font-weight: 800; font-size: 15px; }}
    .feature-card p {{ color: var(--muted); font-size: 14px; }}
    footer {{
      text-align: center;
      padding: 28px 16px;
      color: var(--muted);
      font-size: 12.5px;
      border-top: 1px solid var(--border);
    }}
  </style>
</head>
<body>
  <header class="hero">
    <h1>{name}</h1>
    <p>{tagline}</p>
    <a class="cta" href="{wa_link}" target="_blank" rel="noopener">{cta_text}</a>
  </header>

  <main class="container">
    <section class="grid">
      {features_markup}
    </section>
  </main>

  <footer>
    <p>{name} {("• " + description) if description else ""}</p>
  </footer>
</body>
</html>
"""


class ProjectManager:
    def __init__(self, projects_dir: Optional[Path] = None):
        self.projects_dir = Path(projects_dir) if projects_dir else resolve_projects_dir()
        self.projects_dir.mkdir(parents=True, exist_ok=True)

    def _safe_dir(self, slug: str) -> Path:
        clean = slugify(slug)
        target = (self.projects_dir / clean).resolve()
        target.relative_to(self.projects_dir.resolve())
        return target

    def load_meta(self, slug: str) -> Optional[Dict[str, Any]]:
        proj_dir = self._safe_dir(slug)
        meta_path = proj_dir / META_FILENAME
        if meta_path.is_file():
            try:
                return json.loads(meta_path.read_text(encoding="utf-8"))
            except json.JSONDecodeError:
                pass
        if proj_dir.is_dir() and (proj_dir / "index.html").is_file():
            return {
                "slug": proj_dir.name,
                "name": proj_dir.name.replace("-", " ").replace("_", " ").title(),
                "type": "site",
                "description": "",
                "theme": {},
                "github": {},
            }
        return None

    def save_meta(self, slug: str, meta: Dict[str, Any]) -> Dict[str, Any]:
        proj_dir = self._safe_dir(slug)
        proj_dir.mkdir(parents=True, exist_ok=True)
        meta["slug"] = proj_dir.name
        meta["updated_at"] = utc_now()
        meta.setdefault("created_at", meta["updated_at"])
        meta.setdefault("github", {})
        (proj_dir / META_FILENAME).write_text(
            json.dumps(meta, ensure_ascii=False, indent=2),
            encoding="utf-8",
        )
        return meta

    def list_projects(self) -> List[Dict[str, Any]]:
        items = []
        if not self.projects_dir.exists():
            return items
        for entry in sorted(self.projects_dir.iterdir(), key=lambda p: p.stat().st_mtime, reverse=True):
            if entry.is_dir() and (entry / "index.html").is_file():
                meta = self.load_meta(entry.name) or {}
                github = meta.get("github") or {}
                items.append({
                    "slug": entry.name,
                    "name": meta.get("name") or entry.name.replace("-", " ").title(),
                    "type": meta.get("type") or "site",
                    "description": meta.get("description") or "",
                    "pages_url": github.get("pages_url") or "",
                    "repo": github.get("repo") or "",
                    "updated_at": meta.get("updated_at") or "",
                    "path": str(entry),
                })
        return items

    def create_site(
        self,
        name: str,
        project_type: str = "cardapio",
        tagline: str = "",
        description: str = "",
        primary_color: str = "",
        bg_color: str = "",
        mode: str = "dark",
        whatsapp: str = "",
        cta_text: str = "",
        items: Optional[List[Dict[str, Any]]] = None,
        custom_html: str = "",
        slug: str = "",
    ) -> Dict[str, Any]:
        final_slug = slugify(slug or name)
        proj_dir = self._safe_dir(final_slug)
        proj_dir.mkdir(parents=True, exist_ok=True)

        existing = self.load_meta(final_slug) or {}
        spec = {
            "slug": final_slug,
            "name": name or existing.get("name") or final_slug.replace("-", " ").title(),
            "type": (project_type or existing.get("type") or "cardapio").lower(),
            "tagline": tagline or existing.get("tagline") or "",
            "description": description or existing.get("description") or "",
            "whatsapp": clean_phone(whatsapp) or existing.get("whatsapp") or "",
            "cta_text": cta_text or existing.get("cta_text") or "",
            "theme": {
                "primary_color": sanitize_color(
                    primary_color or (existing.get("theme") or {}).get("primary_color"),
                    "#f97316" if project_type == "cardapio" else "#00c6ff",
                ),
                "bg_color": sanitize_color(
                    bg_color or (existing.get("theme") or {}).get("bg_color"),
                    "#0b0f19" if mode != "light" else "#f8fafc",
                ),
                "mode": mode or (existing.get("theme") or {}).get("mode") or "dark",
            },
            "items": items if items is not None else (existing.get("items") or []),
            "github": existing.get("github") or {},
            "created_at": existing.get("created_at") or utc_now(),
        }

        html_out = custom_html.strip() if custom_html and "<html" in custom_html.lower() else render_project_html(spec)
        (proj_dir / "index.html").write_text(html_out, encoding="utf-8")
        self.save_meta(final_slug, spec)
        return spec

    def update_site(
        self,
        slug: str,
        name: Optional[str] = None,
        tagline: Optional[str] = None,
        primary_color: Optional[str] = None,
        bg_color: Optional[str] = None,
        mode: Optional[str] = None,
        whatsapp: Optional[str] = None,
        add_items: Optional[List[Dict[str, Any]]] = None,
        update_item_price: Optional[Dict[str, str]] = None,
        replacements: Optional[List[Dict[str, str]]] = None,
        custom_html: Optional[str] = None,
    ) -> Dict[str, Any]:
        meta = self.load_meta(slug)
        if not meta:
            raise FileNotFoundError(f"Projeto '{slug}' não encontrado.")

        proj_dir = self._safe_dir(slug)
        index_path = proj_dir / "index.html"

        if custom_html and "<html" in custom_html.lower():
            index_path.write_text(custom_html.strip(), encoding="utf-8")
            self.save_meta(slug, meta)
            return meta

        changed_spec = False
        if name:
            meta["name"] = name
            changed_spec = True
        if tagline:
            meta["tagline"] = tagline
            changed_spec = True
        if whatsapp:
            meta["whatsapp"] = clean_phone(whatsapp)
            changed_spec = True

        theme = meta.setdefault("theme", {})
        if primary_color:
            theme["primary_color"] = sanitize_color(primary_color, theme.get("primary_color", "#f97316"))
            changed_spec = True
        if bg_color:
            theme["bg_color"] = sanitize_color(bg_color, theme.get("bg_color", "#0b0f19"))
            changed_spec = True
        if mode:
            theme["mode"] = mode
            changed_spec = True

        items = meta.setdefault("items", [])
        if add_items:
            items.extend(add_items)
            changed_spec = True

        if update_item_price and isinstance(update_item_price, dict):
            target_name = str(update_item_price.get("name") or "").lower().strip()
            new_price = str(update_item_price.get("price") or "").strip()
            if target_name and new_price:
                for it in items:
                    if target_name in str(it.get("name", "")).lower():
                        it["price"] = new_price
                        changed_spec = True

        if changed_spec and (meta.get("items") or meta.get("type") in ("cardapio", "site")):
            index_path.write_text(render_project_html(meta), encoding="utf-8")

        if replacements and index_path.is_file():
            content = index_path.read_text(encoding="utf-8")
            for rep in replacements:
                old = str(rep.get("old") or "")
                new = str(rep.get("new") or "")
                if old:
                    content = content.replace(old, new)
            index_path.write_text(content, encoding="utf-8")

        self.save_meta(slug, meta)
        return meta

    def update_github_meta(self, slug: str, github_info: Dict[str, Any]) -> Dict[str, Any]:
        meta = self.load_meta(slug) or {"slug": slugify(slug), "name": slug}
        gh = meta.setdefault("github", {})
        gh.update(github_info)
        gh["last_deployed_at"] = utc_now()
        return self.save_meta(slug, meta)
