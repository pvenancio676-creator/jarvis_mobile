#!/usr/bin/env python3
"""
J.A.R.V.I.S. Super Studio - Rodapés Responsivos, Botão Compartilhar Nativo & WhatsApp Flutuante
Estilos: footer_multi, footer_minimal, footer_store
"""

import html
from datetime import datetime
from typing import Any, Dict, Tuple


def render_footer(
    footer_cfg: Dict[str, Any],
    blueprint: Dict[str, Any],
    theme: Dict[str, Any],
    has_menu_cart: bool = False,
) -> Tuple[str, str, str]:
    style = str(footer_cfg.get("style") or ("footer_store" if has_menu_cart else "footer_multi")).lower()
    brand = html.escape(str(blueprint.get("name") or "Marca"))
    desc = html.escape(str(footer_cfg.get("text") or blueprint.get("tagline") or "Qualidade e atendimento direto para você."))
    wa = blueprint.get("whatsapp") or ""
    year = datetime.now().year
    pad_extra = " has-cart-pad" if has_menu_cart else ""

    share_btn = (
        '<button type="button" class="btn btn-outline btn-sm studio-share-btn" id="studioNativeShareBtn">'
        '📤 Compartilhar esta página</button>'
    )

    if style in ("footer_minimal", "footer_store"):
        f_html = f"""
<footer class="studio-footer minimal{pad_extra}">
  <div class="container foot-min-inner">
    <strong>{brand}</strong>
    <span>{desc}</span>
    {share_btn}
    <small>© {year} {brand} • Todos os direitos reservados</small>
  </div>
</footer>"""
    else:
        f_html = f"""
<footer class="studio-footer{pad_extra}">
  <div class="container foot-grid">
    <div>
      <strong class="foot-brand">{brand}</strong>
      <p class="foot-desc">{desc}</p>
      <div style="margin-top:12px;">{share_btn}</div>
    </div>
    <div>
      <h4>Navegação</h4>
      <div class="foot-links">
        <a href="#">Início</a>
        <a href="#servicos">Serviços</a>
        <a href="#depoimentos">Avaliações</a>
        <a href="#contato">Contato</a>
      </div>
    </div>
    <div>
      <h4>Atendimento</h4>
      <p class="foot-desc">Tire dúvidas ou faça seu pedido direto pelo WhatsApp.</p>
      <a class="btn btn-primary btn-sm" style="margin-top:10px;" href="{f'https://wa.me/{wa}' if wa else 'https://wa.me/?text=Ol%C3%A1!%20Gostaria%20de%20mais%20informa%C3%A7%C3%B5es.'}" target="_blank" rel="noopener">📲 Chamar no WhatsApp</a>
    </div>
  </div>
  <div class="container foot-bottom">
    <small>© {year} {brand}. Todos os direitos reservados.</small>
  </div>
</footer>"""

    f_css = """
/* === Footer, Native Share & Floating WhatsApp === */
.studio-footer {
  border-top: 1px solid var(--border);
  background: var(--surface);
  padding-top: 40px;
  padding-bottom: 28px;
}
.studio-footer.has-cart-pad { padding-bottom: 96px; }
.foot-grid { display: grid; grid-template-columns: 1fr; gap: 26px; margin-bottom: 26px; }
@media (min-width: 760px) { .foot-grid { grid-template-columns: 1.4fr 0.8fr 1fr; } }
.foot-brand { font-size: 20px; font-family: var(--font-heading); display: block; margin-bottom: 8px; }
.foot-desc { font-size: 13.5px; color: var(--muted); }
.studio-footer h4 { font-size: 14px; margin-bottom: 10px; color: var(--primary); }
.foot-links { display: flex; flex-direction: column; gap: 7px; font-size: 13.5px; color: var(--muted); }
.foot-links a:hover { color: var(--primary); }
.foot-bottom { border-top: 1px solid var(--border); padding-top: 16px; text-align: center; color: var(--muted); font-size: 12px; }
.foot-min-inner { display: flex; flex-direction: column; align-items: center; text-align: center; gap: 10px; color: var(--muted); font-size: 13px; }
.foot-min-inner strong { color: var(--text); font-size: 16px; }
"""

    f_js = """
(function initNativeShare() {
  const btn = document.getElementById("studioNativeShareBtn");
  if (!btn) return;
  btn.addEventListener("click", async () => {
    const shareData = { title: document.title, text: document.title, url: window.location.href };
    if (navigator.share) {
      try { await navigator.share(shareData); return; } catch (e) {}
    }
    try {
      await navigator.clipboard.writeText(window.location.href);
      if (window.studioToast) window.studioToast("🔗 Link copiado! Agora é só colar e compartilhar.");
    } catch (e) {
      if (window.studioToast) window.studioToast("Copie o endereço na barra do navegador.");
    }
  });
})();
"""
    return f_html, f_css, f_js


def render_floating_whatsapp(blueprint: Dict[str, Any], theme: Dict[str, Any]) -> Tuple[str, str]:
    wa = blueprint.get("whatsapp") or ""
    if not wa:
        return "", ""
    w_html = f"""
<a class="float-wa-btn" href="https://wa.me/{wa}" target="_blank" rel="noopener" aria-label="Falar no WhatsApp">
  <span>💬</span>
  <span class="fwa-label">WhatsApp</span>
</a>"""
    w_css = """
.float-wa-btn {
  position: fixed;
  right: 16px;
  bottom: max(18px, env(safe-area-inset-bottom));
  z-index: 55;
  display: inline-flex;
  align-items: center;
  gap: 8px;
  padding: 12px 16px;
  border-radius: 999px;
  background: #25d366;
  color: #ffffff;
  font-weight: 800;
  font-size: 13.5px;
  box-shadow: 0 10px 28px rgba(37, 211, 102, 0.42);
  transition: transform 0.2s ease;
}
.float-wa-btn:hover { transform: scale(1.05); }
@media (max-width: 420px) { .fwa-label { display: none; } .float-wa-btn { padding: 13px 15px; } }
"""
    return w_html, w_css
