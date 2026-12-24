#!/usr/bin/env python3
"""
J.A.R.V.I.S. Super Studio - Design System Responsivo (320px até 4K)
- 10 paletas de direção de arte curadas + verificação de contraste WCAG
- 8 pares de tipografia profissional (Google Fonts) com escala fluida clamp()
- Base CSS Mobile-First com zero overflow horizontal
- Gerador automático de Favicon SVG + Meta Tags Open Graph (WhatsApp/Instagram)
"""

import html
import re
import urllib.parse
from typing import Any, Dict, Optional, Tuple

NAMED_COLORS = {
    "laranja": "#f97316",
    "vermelho": "#ef4444",
    "vinho": "#9f1239",
    "azul": "#3b82f6",
    "azul marinho": "#1d4ed8",
    "ciano": "#06b6d4",
    "turquesa": "#14b8a6",
    "verde": "#10b981",
    "esmeralda": "#059669",
    "roxo": "#8b5cf6",
    "violeta": "#7c3aed",
    "rosa": "#ec4899",
    "amarelo": "#eab308",
    "dourado": "#d4a853",
    "ouro": "#d4a853",
    "marrom": "#92400e",
    "cafe": "#78350f",
    "preto": "#090d16",
    "branco": "#f8fafc",
    "escuro": "#090d16",
    "claro": "#f8fafc",
}

FONT_PAIRS: Dict[str, Dict[str, str]] = {
    "modern_sans": {
        "name": "Plus Jakarta Sans + Inter",
        "heading": "'Plus Jakarta Sans', system-ui, sans-serif",
        "body": "'Inter', system-ui, sans-serif",
        "google_url": "https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&family=Plus+Jakarta+Sans:wght@600;700;800&display=swap",
    },
    "luxury_serif": {
        "name": "Playfair Display + Inter",
        "heading": "'Playfair Display', Georgia, serif",
        "body": "'Inter', system-ui, sans-serif",
        "google_url": "https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600&family=Playfair+Display:wght@600;700;800&display=swap",
    },
    "cyber_tech": {
        "name": "Space Grotesk + Inter",
        "heading": "'Space Grotesk', system-ui, sans-serif",
        "body": "'Inter', system-ui, sans-serif",
        "google_url": "https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600&family=Space+Grotesk:wght@600;700&display=swap",
    },
    "food_bold": {
        "name": "Outfit + DM Sans",
        "heading": "'Outfit', system-ui, sans-serif",
        "body": "'DM Sans', system-ui, sans-serif",
        "google_url": "https://fonts.googleapis.com/css2?family=DM+Sans:wght@400;500;700&family=Outfit:wght@600;700;800;900&display=swap",
    },
    "editorial_warm": {
        "name": "Fraunces + Plus Jakarta Sans",
        "heading": "'Fraunces', Georgia, serif",
        "body": "'Plus Jakarta Sans', system-ui, sans-serif",
        "google_url": "https://fonts.googleapis.com/css2?family=Fraunces:opsz,wght@9..144,600;9..144,700&family=Plus+Jakarta+Sans:wght@400;500;600;700&display=swap",
    },
    "bold_display": {
        "name": "Bebas Neue + Inter",
        "heading": "'Bebas Neue', Impact, sans-serif",
        "body": "'Inter', system-ui, sans-serif",
        "google_url": "https://fonts.googleapis.com/css2?family=Bebas+Neue&family=Inter:wght@400;500;600;700&display=swap",
    },
    "friendly_pop": {
        "name": "Poppins + Inter",
        "heading": "'Poppins', system-ui, sans-serif",
        "body": "'Inter', system-ui, sans-serif",
        "google_url": "https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600&family=Poppins:wght@600;700;800&display=swap",
    },
    "creative_studio": {
        "name": "Syne + Inter",
        "heading": "'Syne', system-ui, sans-serif",
        "body": "'Inter', system-ui, sans-serif",
        "google_url": "https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600&family=Syne:wght@700;800&display=swap",
    },
}

ART_PRESETS: Dict[str, Dict[str, Any]] = {
    "food_vibrante": {
        "mode": "dark",
        "primary": "#f97316",
        "secondary": "#ef4444",
        "bg": "#0c0a09",
        "surface": "#1c1917",
        "surface_2": "#26221f",
        "text": "#fafaf9",
        "muted": "#a8a29e",
        "font_pair": "food_bold",
        "background_fx": "spotlight",
        "radius": "18px",
    },
    "luxo_editorial": {
        "mode": "dark",
        "primary": "#d4a853",
        "secondary": "#f59e0b",
        "bg": "#0a0a0c",
        "surface": "#141418",
        "surface_2": "#1c1c22",
        "text": "#f8f5ef",
        "muted": "#a19d95",
        "font_pair": "luxury_serif",
        "background_fx": "grain",
        "radius": "14px",
    },
    "cyber_futurista": {
        "mode": "dark",
        "primary": "#00e5ff",
        "secondary": "#7c3aed",
        "bg": "#050914",
        "surface": "#0d1629",
        "surface_2": "#13203b",
        "text": "#ecf8ff",
        "muted": "#8aa4c2",
        "font_pair": "cyber_tech",
        "background_fx": "grid_neon",
        "radius": "16px",
    },
    "minimal_apple": {
        "mode": "light",
        "primary": "#0f172a",
        "secondary": "#2563eb",
        "bg": "#f8fafc",
        "surface": "#ffffff",
        "surface_2": "#f1f5f9",
        "text": "#0f172a",
        "muted": "#475569",
        "font_pair": "modern_sans",
        "background_fx": "clean",
        "radius": "20px",
    },
    "organico_natural": {
        "mode": "light",
        "primary": "#15803d",
        "secondary": "#ca8a04",
        "bg": "#faf8f4",
        "surface": "#ffffff",
        "surface_2": "#f3efe6",
        "text": "#1c241e",
        "muted": "#56635a",
        "font_pair": "editorial_warm",
        "background_fx": "waves",
        "radius": "18px",
    },
    "corporativo_premium": {
        "mode": "light",
        "primary": "#1d4ed8",
        "secondary": "#0ea5e9",
        "bg": "#f8fafc",
        "surface": "#ffffff",
        "surface_2": "#eff6ff",
        "text": "#0f172a",
        "muted": "#475569",
        "font_pair": "modern_sans",
        "background_fx": "dots",
        "radius": "14px",
    },
    "neon_dark": {
        "mode": "dark",
        "primary": "#a855f7",
        "secondary": "#ec4899",
        "bg": "#080612",
        "surface": "#130f24",
        "surface_2": "#1d1736",
        "text": "#f5f3ff",
        "muted": "#a79ec4",
        "font_pair": "creative_studio",
        "background_fx": "aurora",
        "radius": "18px",
    },
    "glass_moderno": {
        "mode": "dark",
        "primary": "#38bdf8",
        "secondary": "#818cf8",
        "bg": "#060b18",
        "surface": "rgba(18, 28, 52, 0.72)",
        "surface_2": "rgba(30, 46, 82, 0.65)",
        "text": "#f0f9ff",
        "muted": "#94a3b8",
        "font_pair": "modern_sans",
        "background_fx": "liquid_glass",
        "radius": "22px",
    },
    "barber_classic": {
        "mode": "dark",
        "primary": "#d97706",
        "secondary": "#b45309",
        "bg": "#0c0b0a",
        "surface": "#171513",
        "surface_2": "#221f1c",
        "text": "#faf7f2",
        "muted": "#a8a095",
        "font_pair": "bold_display",
        "background_fx": "grain",
        "radius": "12px",
    },
    "pastel_doceria": {
        "mode": "light",
        "primary": "#db2777",
        "secondary": "#f472b6",
        "bg": "#fff7fb",
        "surface": "#ffffff",
        "surface_2": "#fce7f3",
        "text": "#311022",
        "muted": "#7a4c64",
        "font_pair": "friendly_pop",
        "background_fx": "mesh",
        "radius": "22px",
    },
}


def sanitize_color(color: Optional[str], default: str) -> str:
    if not color:
        return default
    c = str(color).strip()
    if re.match(r"^#[0-9a-fA-F]{6}$", c):
        return c.lower()
    if re.match(r"^#[0-9a-fA-F]{3}$", c):
        return "#" + "".join(ch * 2 for ch in c[1:]).lower()
    return NAMED_COLORS.get(c.lower(), default)


def _hex_to_rgb(hex_color: str) -> Tuple[int, int, int]:
    h = sanitize_color(hex_color, "#00c6ff").lstrip("#")
    return int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16)


def relative_luminance(hex_color: str) -> float:
    r, g, b = _hex_to_rgb(hex_color)
    vals = []
    for c in (r, g, b):
        s = c / 255.0
        vals.append(s / 12.92 if s <= 0.03928 else ((s + 0.055) / 1.055) ** 2.4)
    return 0.2126 * vals[0] + 0.7152 * vals[1] + 0.0722 * vals[2]


def contrast_text_for(bg_hex: str) -> str:
    """Garante contraste legível (branco ou escuro) sobre botões e badges de qualquer cor."""
    lum = relative_luminance(bg_hex)
    return "#090d16" if lum > 0.48 else "#ffffff"


def _shift_hex(hex_color: str, delta: int) -> str:
    r, g, b = _hex_to_rgb(hex_color)
    nr = max(0, min(255, r + delta))
    ng = max(0, min(255, g + delta))
    nb = max(0, min(255, b + delta))
    return f"#{nr:02x}{ng:02x}{nb:02x}"


def resolve_theme(theme_input: Dict[str, Any], art_style: str = "food_vibrante") -> Dict[str, Any]:
    preset = dict(ART_PRESETS.get(art_style, ART_PRESETS["food_vibrante"]))
    t = theme_input or {}

    custom_bg_raw = t.get("bg_color") or t.get("bg")
    custom_bg = sanitize_color(custom_bg_raw, "") if custom_bg_raw else ""

    mode = str(t.get("mode") or "").lower()
    if mode not in ("dark", "light"):
        if custom_bg:
            mode = "light" if relative_luminance(custom_bg) > 0.45 else "dark"
        else:
            mode = preset["mode"]

    primary = sanitize_color(t.get("primary_color") or t.get("primary"), preset["primary"])
    secondary = sanitize_color(t.get("secondary_color") or t.get("secondary"), preset["secondary"])

    if custom_bg:
        bg = custom_bg
        if mode == "dark":
            surface = t.get("surface") or _shift_hex(bg, 14)
            surface_2 = t.get("surface_2") or _shift_hex(bg, 26)
            text = "#f8fafc"
            muted = "#a1a1aa"
        else:
            surface = t.get("surface") or "#ffffff"
            surface_2 = t.get("surface_2") or _shift_hex(bg, -10)
            text = "#0f172a"
            muted = "#475569"
    elif mode == "light" and preset["mode"] == "dark":
        bg = "#f8fafc"
        surface = "#ffffff"
        surface_2 = "#f1f5f9"
        text = "#0f172a"
        muted = "#475569"
    elif mode == "dark" and preset["mode"] == "light":
        bg = "#090d16"
        surface = "#131b2e"
        surface_2 = "#1b2640"
        text = "#f8fafc"
        muted = "#94a3b8"
    else:
        bg = preset["bg"]
        surface = t.get("surface") or preset["surface"]
        surface_2 = t.get("surface_2") or preset["surface_2"]
        text = preset["text"]
        muted = preset["muted"]

    font_key = str(t.get("font_pair") or preset["font_pair"])
    if font_key not in FONT_PAIRS:
        font_key = preset["font_pair"]
    font = FONT_PAIRS[font_key]

    pr, pg, pb = _hex_to_rgb(primary)
    sr, sg, sb = _hex_to_rgb(secondary)

    border = "rgba(255, 255, 255, 0.11)" if mode == "dark" else "rgba(15, 23, 42, 0.10)"
    border_strong = "rgba(255, 255, 255, 0.22)" if mode == "dark" else "rgba(15, 23, 42, 0.18)"
    shadow = "0 18px 46px rgba(0, 0, 0, 0.42)" if mode == "dark" else "0 14px 36px rgba(15, 23, 42, 0.08)"

    design_engine = str(t.get("design_engine") or "default").strip().lower()
    if design_engine not in ("default", "neobrutalism", "glass3d", "editorial_luxo", "cyber_hud"):
        design_engine = "default"

    return {
        "art_style": art_style,
        "design_engine": design_engine,
        "theme_toggle": bool(t.get("theme_toggle", True)),
        "mode": mode,
        "primary": primary,
        "primary_rgb": f"{pr}, {pg}, {pb}",
        "on_primary": contrast_text_for(primary),
        "secondary": secondary,
        "secondary_rgb": f"{sr}, {sg}, {sb}",
        "bg": bg,
        "surface": surface,
        "surface_2": surface_2,
        "text": text,
        "muted": muted,
        "border": border,
        "border_strong": border_strong,
        "shadow": shadow,
        "radius": str(t.get("radius") or preset["radius"]),
        "font_key": font_key,
        "font_heading": font["heading"],
        "font_body": font["body"],
        "font_url": font["google_url"],
        "background_fx": str(t.get("background_fx") or preset["background_fx"]),
        "animation": str(t.get("animation") or "suave"),
        "sound_fx": bool(t.get("sound_fx", False)),
    }


def generate_favicon_data_uri(name: str, primary: str, bg: str) -> str:
    letter = (re.sub(r"[^a-zA-Z0-9]", "", name or "J")[:1] or "J").upper()
    on_p = contrast_text_for(primary)
    svg = (
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 64 64">'
        f'<rect width="64" height="64" rx="16" fill="{bg}"/>'
        f'<rect x="6" y="6" width="52" height="52" rx="12" fill="{primary}"/>'
        f'<text x="50%" y="54%" dominant-baseline="middle" text-anchor="middle" '
        f'font-family="sans-serif" font-weight="800" font-size="30" fill="{on_p}">{letter}</text>'
        f'</svg>'
    )
    return "data:image/svg+xml," + urllib.parse.quote(svg)


def render_seo_head(spec: Dict[str, Any], theme: Dict[str, Any]) -> str:
    seo = spec.get("seo") or {}
    link_cfg = spec.get("link") or {}
    github = spec.get("github") or {}

    title = html.escape(str(seo.get("title") or spec.get("name") or "Site Profissional"))
    desc = html.escape(str(seo.get("description") or spec.get("tagline") or spec.get("description") or "Criado com J.A.R.V.I.S. Super Studio"))
    og_image = html.escape(str(seo.get("og_image") or ""))
    canonical = html.escape(str(github.get("pages_url") or link_cfg.get("canonical_url") or ""))
    favicon = generate_favicon_data_uri(spec.get("name") or "J", theme["primary"], theme["bg"])

    og_img_tag = f'<meta property="og:image" content="{og_image}" />' if og_image else ""
    og_url_tag = f'<meta property="og:url" content="{canonical}" />' if canonical else ""

    return f"""  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0, viewport-fit=cover" />
  <meta name="theme-color" content="{theme['bg']}" />
  <title>{title}</title>
  <meta name="description" content="{desc}" />
  <meta property="og:type" content="website" />
  <meta property="og:title" content="{title}" />
  <meta property="og:description" content="{desc}" />
  {og_url_tag}
  {og_img_tag}
  <meta name="twitter:card" content="summary_large_image" />
  <meta name="twitter:title" content="{title}" />
  <meta name="twitter:description" content="{desc}" />
  <link rel="icon" type="image/svg+xml" href="{favicon}" />
  <link rel="preconnect" href="https://fonts.googleapis.com" />
  <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin />
  <link href="{theme['font_url']}" rel="stylesheet" />"""


def render_base_css(theme: Dict[str, Any]) -> str:
    """CSS Mobile-First rigoroso: 320px até Monitores 4K sem quebra nem scroll lateral."""
    return f"""
:root {{
  --primary: {theme['primary']};
  --primary-rgb: {theme['primary_rgb']};
  --on-primary: {theme['on_primary']};
  --secondary: {theme['secondary']};
  --secondary-rgb: {theme['secondary_rgb']};
  --bg: {theme['bg']};
  --surface: {theme['surface']};
  --surface-2: {theme['surface_2']};
  --text: {theme['text']};
  --muted: {theme['muted']};
  --border: {theme['border']};
  --border-strong: {theme['border_strong']};
  --shadow: {theme['shadow']};
  --radius: {theme['radius']};
  --font-heading: {theme['font_heading']};
  --font-body: {theme['font_body']};
  --max-w: 1180px;
}}

*, *::before, *::after {{
  box-sizing: border-box;
  margin: 0;
  padding: 0;
}}

html {{
  scroll-behavior: smooth;
  -webkit-text-size-adjust: 100%;
  overflow-x: clip;
}}

body {{
  background: var(--bg);
  color: var(--text);
  font-family: var(--font-body);
  font-size: clamp(14.5px, 1.4vw, 16px);
  line-height: 1.6;
  min-height: 100vh;
  overflow-x: clip;
  position: relative;
  -webkit-font-smoothing: antialiased;
}}

img, svg, canvas, video {{
  max-width: 100%;
  display: block;
}}

a {{
  color: inherit;
  text-decoration: none;
}}

button, input, select, textarea {{
  font-family: inherit;
}}

h1, h2, h3, h4 {{
  font-family: var(--font-heading);
  line-height: 1.15;
  letter-spacing: -0.02em;
}}

.page-content {{
  position: relative;
  z-index: 2;
}}

.container {{
  width: 100%;
  max-width: var(--max-w);
  margin: 0 auto;
  padding-inline: clamp(14px, 4vw, 32px);
}}

.section {{
  padding-block: clamp(44px, 7vw, 88px);
  position: relative;
}}

.section-head {{
  max-width: 680px;
  margin: 0 auto clamp(26px, 4vw, 44px);
  text-align: center;
}}

.section-head.left {{
  margin-left: 0;
  text-align: left;
}}

.eyebrow {{
  display: inline-flex;
  align-items: center;
  gap: 8px;
  padding: 6px 14px;
  border-radius: 999px;
  font-size: 11.5px;
  font-weight: 700;
  letter-spacing: 1.3px;
  text-transform: uppercase;
  color: var(--primary);
  background: rgba(var(--primary-rgb), 0.12);
  border: 1px solid rgba(var(--primary-rgb), 0.32);
  margin-bottom: 14px;
}}

.section-title {{
  font-size: clamp(24px, 4.4vw, 42px);
  font-weight: 800;
  margin-bottom: 10px;
  color: var(--text);
}}

.section-sub {{
  color: var(--muted);
  font-size: clamp(14.5px, 1.8vw, 17px);
  line-height: 1.6;
}}

/* Buttons */
.btn {{
  display: inline-flex;
  align-items: center;
  justify-content: center;
  gap: 9px;
  padding: 13px 24px;
  border-radius: 999px;
  font-weight: 700;
  font-size: 14.5px;
  cursor: pointer;
  border: 1px solid transparent;
  transition: transform 0.2s ease, box-shadow 0.25s ease, background 0.2s ease, border-color 0.2s ease;
  white-space: nowrap;
  min-height: 46px;
}}

.btn:active {{
  transform: scale(0.97);
}}

.btn-primary {{
  background: linear-gradient(135deg, var(--primary), rgba(var(--secondary-rgb), 0.92));
  color: var(--on-primary);
  box-shadow: 0 10px 28px rgba(var(--primary-rgb), 0.32);
}}

.btn-primary:hover {{
  transform: translateY(-2px);
  box-shadow: 0 14px 34px rgba(var(--primary-rgb), 0.44);
}}

.btn-outline {{
  background: rgba(var(--primary-rgb), 0.08);
  border-color: var(--border-strong);
  color: var(--text);
  backdrop-filter: blur(10px);
}}

.btn-outline:hover {{
  border-color: var(--primary);
  background: rgba(var(--primary-rgb), 0.16);
}}

.btn-sm {{
  padding: 9px 16px;
  font-size: 13px;
  min-height: 38px;
}}

/* Universal Glass / Surface Card */
.s-card {{
  background: var(--surface);
  border: 1px solid var(--border);
  border-radius: var(--radius);
  padding: clamp(18px, 3vw, 26px);
  box-shadow: var(--shadow);
  backdrop-filter: blur(14px);
  transition: transform 0.28s cubic-bezier(0.22, 1, 0.36, 1), border-color 0.25s ease, box-shadow 0.28s ease;
  position: relative;
  overflow: hidden;
}}

.s-card:hover {{
  border-color: rgba(var(--primary-rgb), 0.48);
  transform: translateY(-3px);
}}

/* Spotlight glow on cards */
.s-card::before {{
  content: "";
  position: absolute;
  inset: 0;
  background: radial-gradient(360px circle at var(--mx, 50%) var(--my, 0%), rgba(var(--primary-rgb), 0.14), transparent 65%);
  opacity: 0;
  transition: opacity 0.3s ease;
  pointer-events: none;
}}

.s-card:hover::before {{
  opacity: 1;
}}

/* Responsive Grids (Mobile-First) */
.grid-auto {{
  display: grid;
  grid-template-columns: 1fr;
  gap: clamp(14px, 2.2vw, 22px);
}}

@media (min-width: 600px) {{
  .grid-auto.cols-2, .grid-auto.cols-3, .grid-auto.cols-4 {{
    grid-template-columns: repeat(2, minmax(0, 1fr));
  }}
}}

@media (min-width: 960px) {{
  .grid-auto.cols-3 {{
    grid-template-columns: repeat(3, minmax(0, 1fr));
  }}
  .grid-auto.cols-4 {{
    grid-template-columns: repeat(4, minmax(0, 1fr));
  }}
}}

/* Badges */
.tag-pill {{
  display: inline-flex;
  align-items: center;
  gap: 5px;
  padding: 4px 10px;
  border-radius: 999px;
  font-size: 11px;
  font-weight: 700;
  letter-spacing: 0.4px;
  background: rgba(var(--primary-rgb), 0.14);
  color: var(--primary);
  border: 1px solid rgba(var(--primary-rgb), 0.28);
}}

.tag-pill.hot {{
  background: rgba(239, 68, 68, 0.16);
  color: #f87171;
  border-color: rgba(239, 68, 68, 0.35);
}}

.tag-pill.green {{
  background: rgba(16, 185, 129, 0.16);
  color: #34d399;
  border-color: rgba(16, 185, 129, 0.35);
}}

/* Toast feedback */
.studio-toast {{
  position: fixed;
  top: 18px;
  left: 50%;
  transform: translateX(-50%) translateY(-120%);
  z-index: 9999;
  background: var(--surface);
  color: var(--text);
  border: 1px solid rgba(var(--primary-rgb), 0.55);
  box-shadow: 0 12px 34px rgba(0, 0, 0, 0.45);
  padding: 11px 18px;
  border-radius: 999px;
  font-size: 13.5px;
  font-weight: 600;
  transition: transform 0.32s cubic-bezier(0.22, 1, 0.36, 1);
  max-width: calc(100vw - 32px);
  text-align: center;
}}

.studio-toast.show {{
  transform: translateX(-50%) translateY(0);
}}

@media (max-width: 380px) {{
  .btn {{
    padding: 11px 16px;
    font-size: 13.5px;
  }}
  .s-card {{
    padding: 16px;
  }}
}}

/* === Visitor Light / Dark Theme Override === */
:root[data-user-theme="light"] {{
  --bg: #f8fafc;
  --surface: #ffffff;
  --surface-2: #f1f5f9;
  --text: #0f172a;
  --muted: #475569;
  --border: rgba(15, 23, 42, 0.11);
  --border-strong: rgba(15, 23, 42, 0.22);
  --shadow: 0 12px 30px rgba(15, 23, 42, 0.08);
}}
:root[data-user-theme="dark"] {{
  --bg: #090b10;
  --surface: #131620;
  --surface-2: #1c2130;
  --text: #f8fafc;
  --muted: #a1a1aa;
  --border: rgba(255, 255, 255, 0.11);
  --border-strong: rgba(255, 255, 255, 0.22);
  --shadow: 0 18px 46px rgba(0, 0, 0, 0.45);
}}

/* === 4 Personalidades Geométricas (Fase 5) === */
body.engine-neobrutalism .s-card,
body.engine-neobrutalism .m-card-ifood,
body.engine-neobrutalism .m-card-visual {{
  border: 2.5px solid var(--text) !important;
  border-radius: 10px !important;
  box-shadow: 5px 5px 0 var(--primary) !important;
}}
body.engine-neobrutalism .btn-primary {{
  border: 2.5px solid var(--text) !important;
  border-radius: 10px !important;
  box-shadow: 4px 4px 0 var(--text) !important;
}}
body.engine-neobrutalism .btn-primary:hover {{
  transform: translate(-2px, -2px);
  box-shadow: 6px 6px 0 var(--text) !important;
}}

body.engine-glass3d .s-card,
body.engine-glass3d .m-card-ifood,
body.engine-glass3d .m-card-visual {{
  background: color-mix(in srgb, var(--surface) 64%, transparent) !important;
  backdrop-filter: blur(22px) saturate(145%) !important;
  border: 1px solid rgba(255, 255, 255, 0.22) !important;
  border-radius: 24px !important;
  box-shadow: 0 20px 50px rgba(0, 0, 0, 0.28), inset 0 1px 0 rgba(255, 255, 255, 0.28) !important;
}}

body.engine-editorial_luxo .s-card,
body.engine-editorial_luxo .m-card-ifood,
body.engine-editorial_luxo .m-card-visual {{
  border-radius: 4px !important;
  border: 1px solid color-mix(in srgb, var(--primary) 35%, var(--border)) !important;
  box-shadow: none !important;
}}
body.engine-editorial_luxo .btn {{
  border-radius: 4px !important;
  letter-spacing: 1px;
  text-transform: uppercase;
  font-size: 12.5px;
}}

body.engine-cyber_hud .s-card,
body.engine-cyber_hud .m-card-ifood,
body.engine-cyber_hud .m-card-visual {{
  border-radius: 4px 16px 4px 16px !important;
  border: 1px solid rgba(var(--primary-rgb), 0.45) !important;
  box-shadow: 0 0 22px rgba(var(--primary-rgb), 0.14), inset 0 0 16px rgba(var(--primary-rgb), 0.06) !important;
}}
body.engine-cyber_hud .btn-primary {{
  border-radius: 4px 14px 4px 14px !important;
  box-shadow: 0 0 20px rgba(var(--primary-rgb), 0.45) !important;
}}

.studio-theme-fab {{
  position: fixed;
  left: 14px;
  bottom: max(18px, env(safe-area-inset-bottom));
  z-index: 54;
  width: 40px;
  height: 40px;
  border-radius: 999px;
  border: 1px solid var(--border-strong);
  background: var(--surface);
  color: var(--text);
  font-size: 17px;
  display: grid;
  place-items: center;
  cursor: pointer;
  box-shadow: var(--shadow);
  opacity: 0.86;
  transition: transform 0.2s ease, opacity 0.2s ease;
}}
.studio-theme-fab:hover {{ opacity: 1; transform: scale(1.08); }}
@media print {{ .studio-theme-fab, .float-wa-btn, .floating-cart-bar, .studio-nav, .studio-bg-layer {{ display: none !important; }} }}
"""


def render_theme_toggle(theme: Dict[str, Any]) -> Tuple[str, str]:
    if not theme.get("theme_toggle", True):
        return "", ""
    init_mode = theme.get("mode", "dark")
    icon = "☀️" if init_mode == "dark" else "🌙"
    t_html = f'<button type="button" class="studio-theme-fab" id="studioThemeFab" title="Alternar modo claro/escuro" aria-label="Alternar tema">{icon}</button>'
    t_js = f"""
(function initVisitorThemeToggle() {{
  const btn = document.getElementById("studioThemeFab");
  if (!btn) return;
  const root = document.documentElement;
  let cur = localStorage.getItem("studio_theme_" + location.pathname) || "{init_mode}";
  const apply = (m) => {{
    root.setAttribute("data-user-theme", m);
    btn.textContent = m === "dark" ? "☀️" : "🌙";
  }};
  if (localStorage.getItem("studio_theme_" + location.pathname)) apply(cur);
  btn.addEventListener("click", () => {{
    cur = cur === "dark" ? "light" : "dark";
    localStorage.setItem("studio_theme_" + location.pathname, cur);
    apply(cur);
  }});
}})();
"""
    return t_html, t_js

