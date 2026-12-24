#!/usr/bin/env python3
"""
J.A.R.V.I.S. Super Studio v2 - Blocos Especiais de Alto Impacto (Fase 4)
- before_after: Slider "Antes e Depois" interativo (toque no celular e mouse no PC)
- event_invite: Convite Digital Interativo (Contagem regressiva + Mapa + RSVP no WhatsApp)
- countdown_offer: Faixa/Bloco de oferta relâmpago com timer + cupom clicável
- proposal_block: Proposta Comercial interativa (Protótipo clicável, escopo, valor e aprovação WhatsApp)
"""

import html
import json
import urllib.parse
from datetime import datetime, timedelta
from typing import Any, Dict, Tuple


def _wa_href(blueprint: Dict[str, Any], text: str = "") -> str:
    wa = blueprint.get("whatsapp") or ""
    q = urllib.parse.quote(text) if text else ""
    if wa:
        return f"https://wa.me/{wa}?text={q}" if q else f"https://wa.me/{wa}"
    return f"https://wa.me/?text={q}" if q else "#contato"


def render_special_block(
    block_id: str,
    data: Dict[str, Any],
    blueprint: Dict[str, Any],
    theme: Dict[str, Any],
    section_index: int = 0,
) -> Tuple[str, str, str]:
    eyebrow = html.escape(str(data.get("eyebrow") or "Destaque Especial"))
    title = html.escape(str(data.get("title") or ""))
    subtitle = html.escape(str(data.get("subtitle") or ""))
    js = ""

    if block_id == "before_after":
        before_lbl = html.escape(str(data.get("before_label") or "Antes"))
        after_lbl = html.escape(str(data.get("after_label") or "Depois"))
        before_img = html.escape(str(data.get("before_image") or ""))
        after_img = html.escape(str(data.get("after_image") or ""))
        caption = html.escape(str(data.get("caption") or "Arraste a barra para comparar o resultado real."))
        bid = f"ba_{section_index}"

        after_vis = (
            f'<img src="{after_img}" alt="{after_lbl}" />'
            if after_img
            else f'<div class="ba-placeholder after-ph"><span>✨</span><strong>{after_lbl}</strong><small>Resultado final impecável</small></div>'
        )
        before_vis = (
            f'<img src="{before_img}" alt="{before_lbl}" />'
            if before_img
            else f'<div class="ba-placeholder before-ph"><span>📷</span><strong>{before_lbl}</strong><small>Envie as fotos em "Fotos & Logo"</small></div>'
        )

        b_html = f"""
<section class="section" id="antes-depois">
  <div class="container">
    <div class="section-head" data-reveal>
      <span class="eyebrow">{eyebrow or "Transformação Real"}</span>
      <h2 class="section-title">{title or "Antes e Depois"}</h2>
      <p class="section-sub">{subtitle or caption}</p>
    </div>
    <div class="ba-stage s-card" id="{bid}" data-reveal="zoom">
      <div class="ba-layer ba-after">{after_vis}<span class="ba-tag right">{after_lbl}</span></div>
      <div class="ba-layer ba-before" id="{bid}_clip">{before_vis}<span class="ba-tag left">{before_lbl}</span></div>
      <div class="ba-divider" id="{bid}_bar"><span class="ba-knob">⇄</span></div>
      <input type="range" min="5" max="95" value="50" class="ba-range" id="{bid}_range" aria-label="Comparar antes e depois" />
    </div>
  </div>
</section>"""
        js = f"""
(function initBeforeAfter() {{
  const rng = document.getElementById("{bid}_range");
  const clip = document.getElementById("{bid}_clip");
  const bar = document.getElementById("{bid}_bar");
  if (!rng || !clip || !bar) return;
  const sync = () => {{
    const v = rng.value + "%";
    clip.style.clipPath = `inset(0 calc(100% - ${{v}}) 0 0)`;
    bar.style.left = v;
  }};
  rng.addEventListener("input", sync);
  sync();
}})();
"""

    elif block_id == "event_invite":
        default_date = (datetime.now() + timedelta(days=25)).strftime("%Y-%m-%dT19:30")
        event_date_iso = html.escape(str(data.get("event_date") or default_date))
        date_display = html.escape(str(data.get("date_display") or "Sábado • 19h30"))
        location = html.escape(str(data.get("location") or "Espaço Jardim das Flores, Centro"))
        dress_code = html.escape(str(data.get("dress_code") or "Traje Esporte Fino"))
        gift_info = html.escape(str(data.get("gift_info") or "Sua presença é o nosso maior presente!"))
        maps_q = urllib.parse.quote(str(data.get("location") or blueprint.get("name") or "Evento"))
        wa_js = json.dumps(str(blueprint.get("whatsapp") or "")).replace("</", "<\\/")
        ev_name_js = json.dumps(str(blueprint.get("name") or "Evento")).replace("</", "<\\/")

        b_html = f"""
<section class="section" id="convite">
  <div class="container invite-wrap">
    <div class="s-card invite-countdown-card" data-reveal="zoom">
      <span class="eyebrow">⏳ Contagem Regressiva</span>
      <h2 class="section-title">{title or "Falta pouco para celebrarmos!"}</h2>
      <div class="cd-grid" id="eventCountdown" data-target-date="{event_date_iso}">
        <div class="cd-box"><strong id="cdDays">--</strong><span>Dias</span></div>
        <div class="cd-box"><strong id="cdHours">--</strong><span>Horas</span></div>
        <div class="cd-box"><strong id="cdMins">--</strong><span>Min</span></div>
        <div class="cd-box"><strong id="cdSecs">--</strong><span>Seg</span></div>
      </div>
    </div>

    <div class="grid-auto cols-3">
      <div class="s-card inv-info" data-reveal>
        <span class="ico-badge">📅</span>
        <h3>Data & Horário</h3>
        <p>{date_display}</p>
      </div>
      <div class="s-card inv-info" data-reveal>
        <span class="ico-badge">📍</span>
        <h3>Localização</h3>
        <p>{location}</p>
        <a class="srv-link" href="https://www.google.com/maps/search/?api=1&query={maps_q}" target="_blank" rel="noopener">Abrir no Google Maps →</a>
      </div>
      <div class="s-card inv-info" data-reveal>
        <span class="ico-badge">✨</span>
        <h3>Detalhes & Traje</h3>
        <p>{dress_code} • {gift_info}</p>
      </div>
    </div>

    <form class="s-card rsvp-card" id="eventRsvpForm" data-reveal>
      <span class="eyebrow">Confirmação de Presença (RSVP)</span>
      <h3>Confirme sua presença pelo WhatsApp</h3>
      <div class="booking-grid">
        <div class="bf-field"><label>Seu nome completo</label><input type="text" id="rsvpName" placeholder="Ex: Maria Clara" required /></div>
        <div class="bf-field">
          <label>Quantas pessoas (incluindo você)?</label>
          <select id="rsvpGuests">
            <option value="1 pessoa">Só eu (1 pessoa)</option>
            <option value="2 pessoas">2 pessoas</option>
            <option value="3 pessoas">3 pessoas</option>
            <option value="4 pessoas">4 pessoas</option>
            <option value="5+ pessoas">5 ou mais pessoas</option>
          </select>
        </div>
      </div>
      <div class="bf-field"><label>Recado carinhoso (opcional)</label><input type="text" id="rsvpMsg" placeholder="Mal posso esperar!" /></div>
      <button type="submit" class="btn btn-primary full-w">🎉 Confirmar Presença no WhatsApp</button>
    </form>
  </div>
</section>"""
        js = f"""
(function initEventInvite() {{
  const cd = document.getElementById("eventCountdown");
  if (cd) {{
    const target = new Date(cd.dataset.targetDate).getTime();
    const tick = () => {{
      const diff = Math.max(0, target - Date.now());
      const d = Math.floor(diff / 86400000);
      const h = Math.floor((diff % 86400000) / 3600000);
      const m = Math.floor((diff % 3600000) / 60000);
      const s = Math.floor((diff % 60000) / 1000);
      document.getElementById("cdDays").textContent = String(d).padStart(2, "0");
      document.getElementById("cdHours").textContent = String(h).padStart(2, "0");
      document.getElementById("cdMins").textContent = String(m).padStart(2, "0");
      document.getElementById("cdSecs").textContent = String(s).padStart(2, "0");
    }};
    tick();
    setInterval(tick, 1000);
  }}
  const form = document.getElementById("eventRsvpForm");
  if (form) {{
    form.addEventListener("submit", (e) => {{
      e.preventDefault();
      const nm = document.getElementById("rsvpName").value.trim();
      const gs = document.getElementById("rsvpGuests").value;
      const note = document.getElementById("rsvpMsg").value.trim();
      const wa = {wa_js};
      const msg = encodeURIComponent(
        `Olá! Confirmo presença em *${{ {ev_name_js} }}*! 🎉\\n• Nome: ${{nm}}\\n• Pessoas: ${{gs}}${{note ? "\\n• Recado: " + note : ""}}`
      );
      if (window.studioSound) window.studioSound("success");
      window.open(wa ? `https://wa.me/${{wa}}?text=${{msg}}` : `https://wa.me/?text=${{msg}}`, "_blank");
    }});
  }}
}})();
"""

    elif block_id == "countdown_offer":
        raw_h = "".join(ch for ch in str(data.get("hours") if data.get("hours") is not None else 12) if ch.isdigit())
        hours = max(1, min(168, int(raw_h))) if raw_h else 12
        coupon_code = html.escape(str(data.get("coupon_code") or "PRIMEIRA10"))
        cta_lbl = html.escape(str(data.get("cta_text") or "Aproveitar Oferta"))
        cta_href = html.escape(str(data.get("cta_href") or ("#cardapio" if blueprint.get("type") in ("cardapio", "catalogo") else _wa_href(blueprint, f"Olá! Quero aproveitar a oferta com cupom {coupon_code}."))))
        oid = f"cdo_{section_index}"

        b_html = f"""
<section class="section compact-sec">
  <div class="container">
    <div class="offer-timer-banner" data-reveal="zoom">
      <div class="otb-left">
        <span class="tag-pill hot">🔥 Oferta por Tempo Limitado</span>
        <h3>{title or "Condição Especial de Hoje!"}</h3>
        <p>{subtitle or f"Use o cupom abaixo e garanta desconto exclusivo antes do tempo acabar."}</p>
        <button type="button" class="coupon-copy-chip" data-copy-coupon="{coupon_code}">🏷️ Cupom: <strong>{coupon_code}</strong> (toque para copiar)</button>
      </div>
      <div class="otb-right">
        <div class="otb-clock" id="{oid}" data-hours="{hours}">--:--:--</div>
        <a class="btn btn-primary btn-sm" href="{cta_href}">{cta_lbl} →</a>
      </div>
    </div>
  </div>
</section>"""
        js = f"""
(function initOfferCountdown() {{
  const clk = document.getElementById("{oid}");
  if (clk) {{
    let rem = (parseInt(clk.dataset.hours || "12", 10) * 3600) - 73;
    const render = () => {{
      if (rem < 0) rem = 3600;
      const h = String(Math.floor(rem / 3600)).padStart(2, "0");
      const m = String(Math.floor((rem % 3600) / 60)).padStart(2, "0");
      const s = String(rem % 60).padStart(2, "0");
      clk.textContent = `${{h}}:${{m}}:${{s}}`;
      rem--;
    }};
    render();
    setInterval(render, 1000);
  }}
  document.querySelectorAll("[data-copy-coupon]").forEach((btn) => {{
    btn.addEventListener("click", async () => {{
      const code = btn.dataset.copyCoupon;
      try {{ await navigator.clipboard.writeText(code); }} catch (e) {{}}
      if (window.studioToast) window.studioToast(`🏷️ Cupom ${{code}} copiado!`);
    }});
  }});
}})();
"""

    elif block_id == "proposal_block":
        client_name = html.escape(str(data.get("client_name") or blueprint.get("name") or "Cliente"))
        price = html.escape(str(data.get("price") or "R$ 297,00"))
        recurring = html.escape(str(data.get("recurring") or "Pagamento único • Sem mensalidade obrigatória"))
        deadline = html.escape(str(data.get("deadline") or "Entrega em até 48 horas"))
        demo_url = html.escape(str(data.get("demo_url") or ""))
        deliverables = data.get("deliverables") if isinstance(data.get("deliverables"), list) and data.get("deliverables") else [
            "Design moderno e 100% responsivo (celular, tablet e computador)",
            "Pedidos ou agendamentos integrados direto no seu WhatsApp",
            "Link personalizado pronto para colocar na bio do Instagram",
            "QR Code pronto para imprimir em mesas, balcão ou cartões",
            "Publicação online gratuita e suporte pós-entrega",
        ]
        deliv_html = "".join(f'<li><span class="chk-dot">✓</span>{html.escape(str(d))}</li>' for d in deliverables)
        demo_btn = (
            f'<a class="btn btn-outline full-w" href="{demo_url}" target="_blank" rel="noopener">👁️ Ver Protótipo Pronto ao Vivo ↗</a>'
            if demo_url else ""
        )
        wa_approve = _wa_href(
            blueprint,
            f"Olá! Vi a proposta para {data.get('client_name') or blueprint.get('name')} ({data.get('price') or 'valor combinado'}) e quero APROVAR para começarmos!",
        )
        b_html = f"""
<section class="section" id="proposta">
  <div class="container proposal-wrap">
    <div class="s-card prop-main" data-reveal="zoom">
      <div class="prop-top">
        <span class="eyebrow">Proposta Exclusiva • {client_name}</span>
        <h2>{title or f"Projeto Digital Profissional para {client_name}"}</h2>
        <p class="section-sub">{subtitle or "Preparamos uma estrutura sob medida para aumentar suas vendas e facilitar o atendimento pelo WhatsApp."}</p>
      </div>

      <div class="prop-cols">
        <div class="prop-scope">
          <h3>O que está incluso</h3>
          <ul class="hv-list">{deliv_html}</ul>
        </div>
        <div class="prop-invest">
          <span class="tag-pill green">Condição Especial</span>
          <div class="prop-price">{price}</div>
          <p class="muted-small">{recurring}</p>
          <p class="muted-small" style="margin-top:6px;">⚡ {deadline}</p>
          <div class="prop-ctas">
            <a class="btn btn-primary full-w" href="{wa_approve}" target="_blank" rel="noopener">✅ Aprovar Proposta no WhatsApp</a>
            {demo_btn}
          </div>
        </div>
      </div>
    </div>
  </div>
</section>"""
    else:
        return "", "", ""

    css = """
/* === Special Blocks (Antes/Depois, Convite RSVP, Countdown, Proposta) === */
.ba-stage {
  position: relative;
  max-width: 760px;
  height: clamp(260px, 52vw, 440px);
  margin: 0 auto;
  padding: 0 !important;
  overflow: hidden;
  user-select: none;
}
.ba-layer {
  position: absolute;
  inset: 0;
}
.ba-layer img { width: 100%; height: 100%; object-fit: cover; }
.ba-placeholder {
  width: 100%; height: 100%;
  display: flex; flex-direction: column; align-items: center; justify-content: center; gap: 8px;
  text-align: center; padding: 20px;
}
.ba-placeholder span { font-size: 46px; }
.ba-placeholder.before-ph { background: linear-gradient(135deg, #1e293b, #0f172a); color: #cbd5e1; }
.ba-placeholder.after-ph { background: linear-gradient(135deg, rgba(var(--primary-rgb), 0.35), rgba(var(--secondary-rgb), 0.25), var(--bg)); }
.ba-tag {
  position: absolute;
  top: 14px;
  padding: 5px 12px;
  border-radius: 999px;
  background: rgba(0, 0, 0, 0.58);
  color: #ffffff;
  font-size: 12px;
  font-weight: 700;
  backdrop-filter: blur(8px);
}
.ba-tag.left { left: 14px; }
.ba-tag.right { right: 14px; }
.ba-divider {
  position: absolute;
  top: 0; bottom: 0; left: 50%;
  width: 3px;
  background: #ffffff;
  transform: translateX(-50%);
  pointer-events: none;
  box-shadow: 0 0 18px rgba(0,0,0,0.6);
}
.ba-knob {
  position: absolute;
  top: 50%; left: 50%;
  transform: translate(-50%, -50%);
  width: 42px; height: 42px;
  border-radius: 50%;
  background: var(--primary);
  color: var(--on-primary);
  display: grid; place-items: center;
  font-weight: 900; font-size: 18px;
  box-shadow: 0 4px 18px rgba(0,0,0,0.45);
}
.ba-range {
  position: absolute;
  inset: 0;
  width: 100%; height: 100%;
  opacity: 0;
  cursor: ew-resize;
  z-index: 5;
}

/* Convite Digital & RSVP */
.invite-wrap { display: flex; flex-direction: column; gap: 22px; }
.invite-countdown-card { text-align: center; }
.cd-grid {
  display: grid;
  grid-template-columns: repeat(4, minmax(0, 1fr));
  gap: 10px;
  max-width: 520px;
  margin: 18px auto 0;
}
.cd-box {
  background: var(--bg);
  border: 1px solid rgba(var(--primary-rgb), 0.35);
  border-radius: 16px;
  padding: 14px 6px;
}
.cd-box strong { display: block; font-size: clamp(22px, 5vw, 34px); color: var(--primary); font-family: var(--font-heading); }
.cd-box span { font-size: 11px; color: var(--muted); text-transform: uppercase; letter-spacing: 1px; }
.inv-info { display: flex; flex-direction: column; gap: 8px; }
.inv-info p { color: var(--muted); font-size: 14px; }
.rsvp-card { max-width: 720px; width: 100%; margin: 0 auto; display: flex; flex-direction: column; gap: 14px; }

/* Offer Countdown Banner */
.offer-timer-banner {
  background: linear-gradient(135deg, rgba(var(--primary-rgb), 0.2), rgba(var(--secondary-rgb), 0.14), var(--surface));
  border: 1px solid rgba(var(--primary-rgb), 0.45);
  border-radius: var(--radius);
  padding: clamp(18px, 3.5vw, 28px);
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  justify-content: space-between;
  gap: 18px;
}
.otb-left { flex: 1; min-width: 240px; display: flex; flex-direction: column; align-items: flex-start; gap: 8px; }
.otb-left p { color: var(--muted); font-size: 13.5px; }
.coupon-copy-chip {
  padding: 7px 12px;
  border-radius: 10px;
  border: 1px dashed var(--primary);
  background: rgba(var(--primary-rgb), 0.12);
  color: var(--text);
  font-size: 12.5px;
  cursor: pointer;
}
.otb-right { display: flex; flex-direction: column; align-items: center; gap: 10px; }
.otb-clock {
  font-family: var(--font-heading);
  font-size: clamp(26px, 5vw, 34px);
  font-weight: 900;
  color: var(--primary);
  letter-spacing: 2px;
}

/* Proposta Comercial */
.proposal-wrap { max-width: 880px; }
.prop-main { display: flex; flex-direction: column; gap: 24px; }
.prop-cols { display: grid; grid-template-columns: 1fr; gap: 22px; align-items: start; }
@media (min-width: 760px) { .prop-cols { grid-template-columns: 1.25fr 0.85fr; } }
.prop-invest {
  background: var(--bg);
  border: 1px solid rgba(var(--primary-rgb), 0.4);
  border-radius: 18px;
  padding: 20px;
  display: flex;
  flex-direction: column;
  gap: 8px;
}
.prop-price { font-size: clamp(30px, 5vw, 42px); font-weight: 900; color: var(--primary); font-family: var(--font-heading); line-height: 1.1; }
.prop-ctas { display: flex; flex-direction: column; gap: 10px; margin-top: 14px; }
"""
    return b_html, css, js
