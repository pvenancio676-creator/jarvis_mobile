#!/usr/bin/env python3
"""
J.A.R.V.I.S. Super Studio - Blocos de Navegação Responsiva
Estilos: nav_glass, nav_minimal, nav_announcement, nav_menu_app, nav_dashboard
Suporte completo a submenus dropdown no desktop e menu Drawer animado no celular.
"""

import html
from typing import Any, Dict, List, Tuple


def _default_links(blueprint: Dict[str, Any]) -> List[Dict[str, Any]]:
    links: List[Dict[str, Any]] = []
    sec_map = {
        "menu_pro": ("Cardápio" if blueprint.get("type") != "catalogo" else "Catálogo", "#cardapio"),
        "services_grid": ("Serviços", "#servicos"),
        "bento_grid": ("Diferenciais", "#diferenciais"),
        "pricing_table": ("Planos", "#planos"),
        "gallery_portfolio": ("Portfólio", "#galeria"),
        "testimonials": ("Avaliações", "#depoimentos"),
        "booking_whatsapp": ("Agendar", "#agendamento"),
        "faq_accordion": ("Dúvidas", "#faq"),
        "location_hours": ("Contato", "#contato"),
        "kpi_cards": ("Indicadores", "#indicadores"),
        "charts_section": ("Gráficos", "#graficos"),
        "data_table": ("Registros", "#tabela"),
    }
    seen = set()
    for sec in blueprint.get("sections", []):
        b = str(sec.get("block") or "")
        if b in sec_map and b not in seen:
            seen.add(b)
            label, href = sec_map[b]
            links.append({"label": label, "href": href})
    return links[:5]


def render_navigation(
    nav_cfg: Dict[str, Any],
    blueprint: Dict[str, Any],
    theme: Dict[str, Any],
) -> Tuple[str, str, str]:
    style = str(nav_cfg.get("style") or "nav_glass").lower()
    if style == "none" or blueprint.get("type") == "biolink":
        return "", "", ""

    brand = html.escape(str(blueprint.get("name") or "Marca"))
    letter = html.escape((brand[:1] or "J").upper())
    logo_src = html.escape(str(blueprint.get("logo") or ""))
    logo_inner = f'<img src="{logo_src}" alt="{brand}" style="width:100%;height:100%;object-fit:cover;border-radius:10px;" />' if logo_src else letter
    whatsapp = blueprint.get("whatsapp") or ""
    cta_label = html.escape(str(nav_cfg.get("cta_label") or ("Pedir Agora" if blueprint.get("type") == "cardapio" else "Falar no WhatsApp")))
    cta_href = str(nav_cfg.get("cta_href") or ("#cardapio" if blueprint.get("type") == "cardapio" else (f"https://wa.me/{whatsapp}" if whatsapp else "#contato")))
    announcement = html.escape(str(nav_cfg.get("announcement") or ""))

    links = nav_cfg.get("links") if isinstance(nav_cfg.get("links"), list) and nav_cfg.get("links") else _default_links(blueprint)

    desktop_links = []
    mobile_links = []
    for lk in links:
        if not isinstance(lk, dict):
            continue
        lbl = html.escape(str(lk.get("label") or ""))
        href = html.escape(str(lk.get("href") or "#"))
        sub = lk.get("children") if isinstance(lk.get("children"), list) else []
        if sub:
            sub_html = "".join(
                f'<a href="{html.escape(str(s.get("href", "#")))}">{html.escape(str(s.get("label", "")))}</a>'
                for s in sub if isinstance(s, dict)
            )
            desktop_links.append(
                f'<div class="nav-dropdown"><a class="nav-link" href="{href}">{lbl} ▾</a><div class="nav-drop-menu">{sub_html}</div></div>'
            )
            mobile_links.append(f'<a class="mob-link" href="{href}">{lbl}</a>')
        elif lbl:
            desktop_links.append(f'<a class="nav-link" href="{href}">{lbl}</a>')
            mobile_links.append(f'<a class="mob-link" href="{href}">{lbl}</a>')

    ann_html = ""
    if announcement or style == "nav_announcement":
        ann_text = announcement or "✨ Atendimento rápido e orçamento personalizado via WhatsApp"
        ann_html = f'<div class="studio-announce-bar">{ann_text}</div>'

    cta_target = ' target="_blank" rel="noopener"' if cta_href.startswith("http") else ""

    nav_html = f"""
{ann_html}
<header class="studio-nav {style}" id="studioNav">
  <div class="container nav-inner">
    <a href="#" class="nav-brand">
      <span class="nav-logo-mark">{logo_inner}</span>
      <span class="nav-brand-name">{brand}</span>
    </a>

    <nav class="nav-desktop-links" aria-label="Principal">
      {"".join(desktop_links)}
    </nav>

    <div class="nav-right">
      <a class="btn btn-primary btn-sm nav-cta" href="{html.escape(cta_href)}"{cta_target}>{cta_label}</a>
      <button type="button" class="nav-burger" id="navBurgerBtn" aria-label="Abrir menu" aria-expanded="false">
        <span></span><span></span><span></span>
      </button>
    </div>
  </div>
</header>

<div class="nav-mobile-drawer" id="navMobileDrawer" aria-hidden="true">
  <div class="mob-drawer-panel">
    <div class="mob-drawer-top">
      <strong>{brand}</strong>
      <button type="button" id="navDrawerClose" aria-label="Fechar">✕</button>
    </div>
    <div class="mob-drawer-links">
      {"".join(mobile_links)}
      <a class="btn btn-primary full-w" href="{html.escape(cta_href)}"{cta_target}>{cta_label}</a>
    </div>
  </div>
</div>
"""

    nav_css = """
/* === Navigation === */
.studio-announce-bar {
  background: linear-gradient(90deg, var(--primary), var(--secondary));
  color: var(--on-primary);
  text-align: center;
  font-size: 12.5px;
  font-weight: 700;
  padding: 7px 14px;
}
.studio-nav {
  position: sticky;
  top: 0;
  z-index: 50;
  height: 64px;
  display: flex;
  align-items: center;
  background: color-mix(in srgb, var(--bg) 80%, transparent);
  backdrop-filter: blur(16px);
  border-bottom: 1px solid var(--border);
}
.nav-inner {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 14px;
}
.nav-brand {
  display: inline-flex;
  align-items: center;
  gap: 10px;
  font-family: var(--font-heading);
  font-weight: 800;
  font-size: 17px;
  min-width: 0;
}
.nav-logo-mark {
  width: 34px;
  height: 34px;
  border-radius: 10px;
  background: linear-gradient(135deg, var(--primary), var(--secondary));
  color: var(--on-primary);
  display: grid;
  place-items: center;
  font-weight: 900;
  flex-shrink: 0;
}
.nav-brand-name {
  white-space: nowrap;
  overflow: hidden;
  text-overflow: ellipsis;
  max-width: 170px;
}
.nav-desktop-links {
  display: none;
  align-items: center;
  gap: 22px;
}
@media (min-width: 820px) {
  .nav-desktop-links { display: flex; }
  .nav-brand-name { max-width: 260px; }
}
.nav-link {
  font-size: 14px;
  font-weight: 600;
  color: var(--muted);
  transition: color 0.2s ease;
}
.nav-link:hover { color: var(--primary); }
.nav-dropdown { position: relative; }
.nav-drop-menu {
  position: absolute;
  top: 100%;
  left: 0;
  min-width: 180px;
  padding: 8px;
  border-radius: 14px;
  background: var(--surface);
  border: 1px solid var(--border-strong);
  box-shadow: var(--shadow);
  display: none;
  flex-direction: column;
  gap: 4px;
}
.nav-dropdown:hover .nav-drop-menu { display: flex; }
.nav-drop-menu a { padding: 8px 10px; border-radius: 8px; font-size: 13.5px; color: var(--text); }
.nav-drop-menu a:hover { background: rgba(var(--primary-rgb), 0.14); color: var(--primary); }
.nav-right { display: flex; align-items: center; gap: 10px; }
.nav-cta { display: none; }
@media (min-width: 480px) {
  .nav-cta { display: inline-flex; }
}
.nav-burger {
  width: 40px;
  height: 40px;
  border-radius: 11px;
  border: 1px solid var(--border-strong);
  background: var(--surface);
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  gap: 5px;
  cursor: pointer;
}
.nav-burger span {
  width: 18px;
  height: 2px;
  background: var(--text);
  border-radius: 2px;
}
@media (min-width: 820px) {
  .nav-burger { display: none; }
}
.nav-mobile-drawer {
  position: fixed;
  inset: 0;
  z-index: 95;
  background: rgba(0, 0, 0, 0.62);
  backdrop-filter: blur(6px);
  opacity: 0;
  pointer-events: none;
  transition: opacity 0.22s ease;
  display: flex;
  justify-content: flex-end;
}
.nav-mobile-drawer.open { opacity: 1; pointer-events: auto; }
.mob-drawer-panel {
  width: min(300px, 84vw);
  height: 100%;
  background: var(--bg);
  border-left: 1px solid var(--border-strong);
  padding: 18px;
  display: flex;
  flex-direction: column;
  gap: 18px;
  transform: translateX(100%);
  transition: transform 0.28s cubic-bezier(0.22, 1, 0.36, 1);
}
.nav-mobile-drawer.open .mob-drawer-panel { transform: translateX(0); }
.mob-drawer-top {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding-bottom: 12px;
  border-bottom: 1px solid var(--border);
}
.mob-drawer-top button {
  width: 34px;
  height: 34px;
  border-radius: 10px;
  border: 1px solid var(--border);
  background: var(--surface);
  color: var(--text);
  cursor: pointer;
}
.mob-drawer-links { display: flex; flex-direction: column; gap: 8px; }
.mob-link {
  padding: 12px 14px;
  border-radius: 12px;
  background: var(--surface);
  border: 1px solid var(--border);
  font-weight: 600;
  font-size: 14.5px;
}
"""

    nav_js = """
(function initStudioNav() {
  const burger = document.getElementById("navBurgerBtn");
  const drawer = document.getElementById("navMobileDrawer");
  const closeBtn = document.getElementById("navDrawerClose");
  if (!burger || !drawer) return;
  const setOpen = (open) => {
    drawer.classList.toggle("open", open);
    drawer.setAttribute("aria-hidden", String(!open));
    burger.setAttribute("aria-expanded", String(open));
  };
  burger.addEventListener("click", () => setOpen(true));
  if (closeBtn) closeBtn.addEventListener("click", () => setOpen(false));
  drawer.addEventListener("click", (e) => {
    if (e.target === drawer || e.target.closest("a")) setOpen(false);
  });
})();
"""
    return nav_html, nav_css, nav_js
