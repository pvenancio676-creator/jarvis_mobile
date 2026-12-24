#!/usr/bin/env python3
"""
J.A.R.V.I.S. Super Studio - Blocos de Marketing, Conversão & Agendamento
Blocos:
- bento_grid, services_grid, feature_tabs, pricing_table, comparison,
  how_it_works, trust_badges, cta_banner, booking_whatsapp, biolink_links
"""

import html
import json
import urllib.parse
from typing import Any, Dict, Tuple


def _wa_href(blueprint: Dict[str, Any], text: str = "") -> str:
    wa = blueprint.get("whatsapp") or ""
    q = urllib.parse.quote(text) if text else ""
    if wa:
        return f"https://wa.me/{wa}?text={q}" if q else f"https://wa.me/{wa}"
    return f"https://wa.me/?text={q}" if q else "#contato"


def render_marketing_block(
    block_id: str,
    data: Dict[str, Any],
    blueprint: Dict[str, Any],
    theme: Dict[str, Any],
    section_index: int = 0,
) -> Tuple[str, str, str]:
    eyebrow = html.escape(str(data.get("eyebrow") or "Destaques"))
    title = html.escape(str(data.get("title") or ""))
    subtitle = html.escape(str(data.get("subtitle") or ""))
    js = ""

    if block_id == "bento_grid":
        cards = data.get("cards") if isinstance(data.get("cards"), list) else []
        cards_html = []
        for idx, c in enumerate(cards):
            if not isinstance(c, dict):
                continue
            wide = " bento-wide" if idx in (0, 3) else ""
            ico = html.escape(str(c.get("icon") or "✦"))
            ctitle = html.escape(str(c.get("title") or ""))
            cdesc = html.escape(str(c.get("desc") or c.get("description") or ""))
            tag = html.escape(str(c.get("tag") or ""))
            cards_html.append(f"""
            <article class="s-card bento-item{wide}" data-tilt data-reveal style="--delay:{idx*70}ms">
              <div class="bento-top">
                <span class="ico-badge">{ico}</span>
                {f'<span class="tag-pill">{tag}</span>' if tag else ''}
              </div>
              <h3>{ctitle}</h3>
              <p>{cdesc}</p>
            </article>""")
        b_html = f"""
<section class="section" id="diferenciais">
  <div class="container">
    <div class="section-head" data-reveal>
      <span class="eyebrow">{eyebrow}</span>
      <h2 class="section-title">{title or "Por que escolher a nossa marca"}</h2>
      {f'<p class="section-sub">{subtitle}</p>' if subtitle else ''}
    </div>
    <div class="bento-grid">{"".join(cards_html)}</div>
  </div>
</section>"""

    elif block_id == "services_grid":
        items = data.get("items") if isinstance(data.get("items"), list) else []
        cols = "cols-3" if len(items) >= 3 else "cols-2"
        cards_html = []
        for idx, it in enumerate(items):
            if not isinstance(it, dict):
                continue
            ico = html.escape(str(it.get("icon") or "⚡"))
            ititle = html.escape(str(it.get("name") or it.get("title") or f"Serviço {idx+1}"))
            idesc = html.escape(str(it.get("desc") or it.get("description") or ""))
            price = html.escape(str(it.get("price") or ""))
            wa = _wa_href(blueprint, f"Olá! Tenho interesse em: {it.get('name') or it.get('title') or 'serviço'}.")
            cards_html.append(f"""
            <article class="s-card srv-card" data-tilt data-reveal style="--delay:{idx*65}ms">
              <div class="srv-top">
                <span class="ico-badge">{ico}</span>
                {f'<span class="srv-price">{price}</span>' if price else ''}
              </div>
              <h3>{ititle}</h3>
              <p>{idesc}</p>
              <a class="srv-link" href="{wa}" target="_blank" rel="noopener">Solicitar agora →</a>
            </article>""")
        b_html = f"""
<section class="section" id="servicos">
  <div class="container">
    <div class="section-head" data-reveal>
      <span class="eyebrow">{eyebrow}</span>
      <h2 class="section-title">{title or "Nossos Serviços"}</h2>
      {f'<p class="section-sub">{subtitle}</p>' if subtitle else ''}
    </div>
    <div class="grid-auto {cols}">{"".join(cards_html)}</div>
  </div>
</section>"""

    elif block_id == "feature_tabs":
        tabs = data.get("tabs") if isinstance(data.get("tabs"), list) else []
        tid = f"ftabs_{section_index}"
        btns = []
        panels = []
        for i, t in enumerate(tabs):
            if not isinstance(t, dict):
                continue
            active = " active" if i == 0 else ""
            lbl = html.escape(str(t.get("label") or f"Aba {i+1}"))
            ttitle = html.escape(str(t.get("title") or lbl))
            tdesc = html.escape(str(t.get("desc") or ""))
            bullets = t.get("bullets") if isinstance(t.get("bullets"), list) else []
            bl = "".join(f'<li>✓ {html.escape(str(b))}</li>' for b in bullets[:5])
            btns.append(f'<button type="button" class="ftab-btn{active}" data-ftab="{tid}_{i}">{lbl}</button>')
            panels.append(f"""
            <div class="ftab-panel{active}" id="{tid}_{i}">
              <h3>{ttitle}</h3>
              <p>{tdesc}</p>
              {f'<ul class="ftab-bullets">{bl}</ul>' if bl else ''}
            </div>""")
        b_html = f"""
<section class="section">
  <div class="container">
    <div class="section-head" data-reveal>
      <span class="eyebrow">{eyebrow}</span>
      <h2 class="section-title">{title or "Detalhes em cada etapa"}</h2>
      {f'<p class="section-sub">{subtitle}</p>' if subtitle else ''}
    </div>
    <div class="s-card ftabs-wrap" data-ftabs-root="{tid}" data-reveal>
      <div class="ftab-nav">{"".join(btns)}</div>
      <div class="ftab-body">{"".join(panels)}</div>
    </div>
  </div>
</section>"""
        js = """
(function initFeatureTabs() {
  document.querySelectorAll("[data-ftabs-root]").forEach((root) => {
    root.addEventListener("click", (e) => {
      const btn = e.target.closest("[data-ftab]");
      if (!btn) return;
      const target = btn.dataset.ftab;
      root.querySelectorAll(".ftab-btn").forEach((b) => b.classList.toggle("active", b === btn));
      root.querySelectorAll(".ftab-panel").forEach((p) => p.classList.toggle("active", p.id === target));
    });
  });
})();
"""

    elif block_id == "pricing_table":
        plans = data.get("plans") if isinstance(data.get("plans"), list) else []
        has_annual = any(isinstance(p, dict) and p.get("annual_price") for p in plans)
        toggle_html = (
            '<div class="billing-toggle" id="billingToggle">'
            '<button type="button" class="bt-opt active" data-billing="monthly">Mensal</button>'
            '<button type="button" class="bt-opt" data-billing="annual">Anual <span class="tag-pill green">-20%</span></button>'
            '</div>'
            if has_annual else ""
        )
        cards = []
        for idx, p in enumerate(plans):
            if not isinstance(p, dict):
                continue
            pop = " popular" if p.get("popular") else ""
            pname = html.escape(str(p.get("name") or f"Plano {idx+1}"))
            pm = html.escape(str(p.get("price") or "Consulte"))
            pa = html.escape(str(p.get("annual_price") or pm))
            pdesc = html.escape(str(p.get("desc") or ""))
            feats = p.get("features") if isinstance(p.get("features"), list) else []
            fl = "".join(f'<li><span>✓</span>{html.escape(str(f))}</li>' for f in feats[:7])
            wa = _wa_href(blueprint, f"Olá! Quero contratar o plano {p.get('name', '')}.")
            cards.append(f"""
            <article class="s-card price-card{pop}" data-reveal style="--delay:{idx*80}ms">
              {f'<span class="pop-ribbon">Mais Popular</span>' if p.get("popular") else ''}
              <h3>{pname}</h3>
              <p class="price-desc">{pdesc}</p>
              <div class="price-big" data-price-monthly="{pm}" data-price-annual="{pa}">{pm}</div>
              <ul class="price-feats">{fl}</ul>
              <a class="btn {'btn-primary' if p.get('popular') else 'btn-outline'} full-w" href="{wa}" target="_blank" rel="noopener">Escolher {pname}</a>
            </article>""")
        b_html = f"""
<section class="section" id="planos">
  <div class="container">
    <div class="section-head" data-reveal>
      <span class="eyebrow">{eyebrow}</span>
      <h2 class="section-title">{title or "Planos e Valores"}</h2>
      {f'<p class="section-sub">{subtitle}</p>' if subtitle else ''}
      {toggle_html}
    </div>
    <div class="grid-auto cols-3">{"".join(cards)}</div>
  </div>
</section>"""
        if has_annual:
            js = """
(function initBillingToggle() {
  const wrap = document.getElementById("billingToggle");
  if (!wrap) return;
  wrap.addEventListener("click", (e) => {
    const btn = e.target.closest("[data-billing]");
    if (!btn) return;
    const mode = btn.dataset.billing;
    wrap.querySelectorAll(".bt-opt").forEach((b) => b.classList.toggle("active", b === btn));
    document.querySelectorAll(".price-big").forEach((el) => {
      el.textContent = mode === "annual" ? el.dataset.priceAnnual : el.dataset.priceMonthly;
    });
  });
})();
"""

    elif block_id == "comparison":
        left_title = html.escape(str(data.get("left_title") or "Jeito Comum"))
        right_title = html.escape(str(data.get("right_title") or f"Com {blueprint.get('name', 'a gente')}"))
        left_items = data.get("left_items") if isinstance(data.get("left_items"), list) else []
        right_items = data.get("right_items") if isinstance(data.get("right_items"), list) else []
        b_html = f"""
<section class="section">
  <div class="container">
    <div class="section-head" data-reveal>
      <span class="eyebrow">{eyebrow}</span>
      <h2 class="section-title">{title or "A diferença na prática"}</h2>
    </div>
    <div class="grid-auto cols-2">
      <div class="s-card comp-card bad" data-reveal="left">
        <h3>✕ {left_title}</h3>
        <ul>{"".join(f'<li><span>−</span>{html.escape(str(x))}</li>' for x in left_items)}</ul>
      </div>
      <div class="s-card comp-card good" data-reveal="right">
        <h3>✓ {right_title}</h3>
        <ul>{"".join(f'<li><span>✓</span>{html.escape(str(x))}</li>' for x in right_items)}</ul>
      </div>
    </div>
  </div>
</section>"""

    elif block_id == "how_it_works":
        steps = data.get("steps") if isinstance(data.get("steps"), list) else []
        st_html = "".join(
            f'<div class="s-card step-card" data-reveal style="--delay:{i*75}ms">'
            f'<div class="step-num">0{i+1}</div>'
            f'<h3>{html.escape(str(s.get("title","")))}</h3>'
            f'<p>{html.escape(str(s.get("desc","")))}</p></div>'
            for i, s in enumerate(steps) if isinstance(s, dict)
        )
        b_html = f"""
<section class="section">
  <div class="container">
    <div class="section-head" data-reveal>
      <span class="eyebrow">{eyebrow}</span>
      <h2 class="section-title">{title or "Como Funciona"}</h2>
      {f'<p class="section-sub">{subtitle}</p>' if subtitle else ''}
    </div>
    <div class="grid-auto cols-3">{st_html}</div>
  </div>
</section>"""

    elif block_id == "trust_badges":
        badges = data.get("badges") if isinstance(data.get("badges"), list) else [
            {"icon": "🛡️", "title": "Garantia Total", "desc": "Qualidade comprovada em cada detalhe"},
            {"icon": "⚡", "title": "Entrega Rápida", "desc": "Agilidade sem perder o padrão"},
            {"icon": "💬", "title": "Suporte Humano", "desc": "Atendimento direto pelo WhatsApp"},
            {"icon": "🔒", "title": "100% Seguro", "desc": "Transparência do início ao fim"},
        ]
        bh = "".join(
            f'<div class="s-card trust-item" data-reveal style="--delay:{i*60}ms">'
            f'<span class="trust-ico">{html.escape(str(b.get("icon","★")))}</span>'
            f'<div><strong>{html.escape(str(b.get("title","")))}</strong><p>{html.escape(str(b.get("desc","")))}</p></div></div>'
            for i, b in enumerate(badges[:4]) if isinstance(b, dict)
        )
        b_html = f'<section class="section compact-sec"><div class="container"><div class="grid-auto cols-4">{bh}</div></div></section>'

    elif block_id == "cta_banner":
        cta_btn = html.escape(str(data.get("cta_text") or "Falar Agora no WhatsApp"))
        wa = _wa_href(blueprint, f"Olá {blueprint.get('name', '')}! Vim pelo site e quero atendimento.")
        b_html = f"""
<section class="section">
  <div class="container">
    <div class="cta-banner-box" data-reveal="zoom">
      <span class="eyebrow">{eyebrow}</span>
      <h2>{title or "Pronto para dar o próximo passo?"}</h2>
      <p>{subtitle or "Clique no botão abaixo e fale diretamente com nossa equipe agora mesmo."}</p>
      <a class="btn btn-primary" href="{wa}" target="_blank" rel="noopener">📲 {cta_btn}</a>
    </div>
  </div>
</section>"""

    elif block_id == "booking_whatsapp":
        services = data.get("services") if isinstance(data.get("services"), list) and data.get("services") else ["Atendimento Completo", "Consulta / Avaliação", "Orçamento Personalizado"]
        slots = data.get("slots") if isinstance(data.get("slots"), list) and data.get("slots") else ["09:00", "10:30", "14:00", "16:00", "18:30"]
        opts = "".join(f'<option value="{html.escape(str(s))}">{html.escape(str(s))}</option>' for s in services)
        slot_btns = "".join(f'<button type="button" class="slot-pill{" active" if i==0 else ""}" data-slot="{html.escape(str(s))}">{html.escape(str(s))}</button>' for i, s in enumerate(slots))
        wa_js = json.dumps(str(blueprint.get("whatsapp") or "")).replace("</", "<\\/")
        name_js = json.dumps(str(blueprint.get("name") or "Equipe")).replace("</", "<\\/")
        b_html = f"""
<section class="section" id="agendamento">
  <div class="container">
    <div class="section-head" data-reveal>
      <span class="eyebrow">{eyebrow or "Agendamento Online"}</span>
      <h2 class="section-title">{title or "Reserve seu horário em segundos"}</h2>
      <p class="section-sub">{subtitle or "Escolha o serviço, dia e horário. Enviamos tudo pronto no WhatsApp!"}</p>
    </div>
    <form class="s-card booking-card" id="studioBookingForm" data-reveal>
      <div class="booking-grid">
        <div class="bf-field"><label>Serviço</label><select id="bkService">{opts}</select></div>
        <div class="bf-field"><label>Data preferida</label><input type="date" id="bkDate" required /></div>
        <div class="bf-field"><label>Seu nome</label><input type="text" id="bkName" placeholder="Como podemos te chamar?" required /></div>
        <div class="bf-field"><label>Observação (opcional)</label><input type="text" id="bkNote" placeholder="Alguma preferência?" /></div>
      </div>
      <div class="bf-field">
        <label>Horário disponível</label>
        <div class="slot-pills" id="bkSlots">{slot_btns}</div>
      </div>
      <button type="submit" class="btn btn-primary full-w">📅 Confirmar Agendamento no WhatsApp</button>
    </form>
  </div>
</section>"""
        js = f"""
(function initStudioBooking() {{
  const form = document.getElementById("studioBookingForm");
  if (!form) return;
  let chosenSlot = form.querySelector(".slot-pill.active")?.dataset.slot || "09:00";
  const dateInput = document.getElementById("bkDate");
  if (dateInput && !dateInput.value) {{
    dateInput.value = new Date().toISOString().split("T")[0];
  }}
  form.addEventListener("click", (e) => {{
    const p = e.target.closest(".slot-pill");
    if (!p) return;
    chosenSlot = p.dataset.slot;
    form.querySelectorAll(".slot-pill").forEach((b) => b.classList.toggle("active", b === p));
  }});
  form.addEventListener("submit", (e) => {{
    e.preventDefault();
    const srv = document.getElementById("bkService").value;
    const dt = document.getElementById("bkDate").value;
    const nm = document.getElementById("bkName").value.trim();
    const note = document.getElementById("bkNote").value.trim();
    const wa = {wa_js};
    const msg = encodeURIComponent(
      `Olá *${{ {name_js} }}*! Quero agendar:\\n• Serviço: ${{srv}}\\n• Data: ${{dt}}\\n• Horário: ${{chosenSlot}}\\n• Nome: ${{nm}}${{note ? "\\n• Obs: " + note : ""}}`
    );
    if (window.studioSound) window.studioSound("success");
    window.open(wa ? `https://wa.me/${{wa}}?text=${{msg}}` : `https://wa.me/?text=${{msg}}`, "_blank");
  }});
}})();
"""

    elif block_id == "biolink_links":
        links = data.get("links") if isinstance(data.get("links"), list) else []
        rows = []
        for idx, lk in enumerate(links):
            if not isinstance(lk, dict):
                continue
            ico = html.escape(str(lk.get("icon") or "🔗"))
            lbl = html.escape(str(lk.get("label") or f"Link {idx+1}"))
            sub = html.escape(str(lk.get("sub") or ""))
            href = html.escape(str(lk.get("href") or _wa_href(blueprint)))
            hi = " highlight" if lk.get("highlight") else ""
            rows.append(f"""
            <a class="biolink-btn{hi}" href="{href}" target="_blank" rel="noopener" data-reveal style="--delay:{idx*65}ms">
              <span class="bl-ico">{ico}</span>
              <span class="bl-text"><strong>{lbl}</strong>{f'<small>{sub}</small>' if sub else ''}</span>
              <span class="bl-arr">↗</span>
            </a>""")
        b_html = f'<section class="section compact-sec"><div class="container biolink-stack">{"".join(rows)}</div></section>'
    else:
        return "", "", ""

    css = """
/* === Marketing & Conversion Blocks === */
.compact-sec { padding-block: clamp(22px, 4vw, 44px); }
.ico-badge {
  width: 44px;
  height: 44px;
  border-radius: 13px;
  background: rgba(var(--primary-rgb), 0.14);
  border: 1px solid rgba(var(--primary-rgb), 0.3);
  display: grid;
  place-items: center;
  font-size: 20px;
}
.bento-grid {
  display: grid;
  grid-template-columns: 1fr;
  gap: 16px;
}
@media (min-width: 760px) {
  .bento-grid { grid-template-columns: repeat(3, minmax(0, 1fr)); }
  .bento-wide { grid-column: span 2; }
}
.bento-top, .srv-top { display: flex; justify-content: space-between; align-items: center; margin-bottom: 14px; }
.bento-item h3, .srv-card h3 { font-size: 19px; margin-bottom: 8px; }
.bento-item p, .srv-card p { font-size: 14px; color: var(--muted); }
.srv-card { display: flex; flex-direction: column; }
.srv-price { font-size: 16px; font-weight: 800; color: var(--primary); }
.srv-link { margin-top: auto; padding-top: 16px; font-size: 13.5px; font-weight: 700; color: var(--primary); display: inline-block; }

/* Feature Tabs */
.ftab-nav { display: flex; flex-wrap: wrap; gap: 8px; margin-bottom: 18px; border-bottom: 1px solid var(--border); padding-bottom: 12px; }
.ftab-btn {
  padding: 9px 16px;
  border-radius: 999px;
  border: 1px solid var(--border);
  background: var(--bg);
  color: var(--muted);
  font-weight: 700;
  font-size: 13px;
  cursor: pointer;
}
.ftab-btn.active { background: var(--primary); color: var(--on-primary); border-color: var(--primary); }
.ftab-panel { display: none; }
.ftab-panel.active { display: block; animation: fadeInTab 0.25s ease; }
.ftab-panel h3 { font-size: 22px; margin-bottom: 8px; }
.ftab-panel p { color: var(--muted); margin-bottom: 12px; }
.ftab-bullets { list-style: none; display: grid; gap: 7px; font-size: 14px; }
@keyframes fadeInTab { from { opacity: 0; transform: translateY(6px); } to { opacity: 1; transform: none; } }

/* Pricing */
.billing-toggle {
  display: inline-flex;
  gap: 6px;
  background: var(--surface);
  border: 1px solid var(--border);
  padding: 5px;
  border-radius: 999px;
  margin-top: 16px;
}
.bt-opt {
  border: none;
  background: transparent;
  color: var(--muted);
  padding: 8px 14px;
  border-radius: 999px;
  font-weight: 700;
  font-size: 13px;
  cursor: pointer;
}
.bt-opt.active { background: var(--primary); color: var(--on-primary); }
.price-card { display: flex; flex-direction: column; gap: 12px; }
.price-card.popular { border-color: var(--primary); box-shadow: 0 18px 46px rgba(var(--primary-rgb), 0.22); }
.pop-ribbon {
  align-self: flex-start;
  padding: 4px 10px;
  border-radius: 999px;
  background: var(--primary);
  color: var(--on-primary);
  font-size: 11px;
  font-weight: 800;
  text-transform: uppercase;
}
.price-desc { font-size: 13.5px; color: var(--muted); }
.price-big { font-size: clamp(26px, 4vw, 34px); font-weight: 800; font-family: var(--font-heading); color: var(--primary); }
.price-feats { list-style: none; display: flex; flex-direction: column; gap: 8px; margin-bottom: 10px; flex: 1; font-size: 13.5px; }
.price-feats span { color: var(--primary); font-weight: 800; margin-right: 8px; }

/* Comparison */
.comp-card ul { list-style: none; display: flex; flex-direction: column; gap: 10px; margin-top: 14px; }
.comp-card li { display: flex; gap: 10px; font-size: 14px; color: var(--muted); }
.comp-card.good { border-color: rgba(var(--primary-rgb), 0.5); }
.comp-card.good h3, .comp-card.good li span { color: var(--primary); font-weight: 800; }

/* Steps */
.step-num {
  font-size: 32px;
  font-weight: 900;
  font-family: var(--font-heading);
  color: rgba(var(--primary-rgb), 0.35);
  margin-bottom: 8px;
}
.step-card h3 { margin-bottom: 6px; font-size: 18px; }
.step-card p { font-size: 14px; color: var(--muted); }

/* Trust */
.trust-item { display: flex; align-items: center; gap: 12px; padding: 16px; }
.trust-ico { font-size: 26px; flex-shrink: 0; }
.trust-item strong { display: block; font-size: 14.5px; }
.trust-item p { font-size: 12.5px; color: var(--muted); }

/* CTA Banner */
.cta-banner-box {
  background: linear-gradient(135deg, rgba(var(--primary-rgb), 0.2), rgba(var(--secondary-rgb), 0.14), var(--surface));
  border: 1px solid rgba(var(--primary-rgb), 0.42);
  border-radius: calc(var(--radius) + 6px);
  padding: clamp(28px, 5vw, 56px);
  text-align: center;
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: 12px;
}
.cta-banner-box h2 { font-size: clamp(24px, 4.5vw, 38px); max-width: 640px; }
.cta-banner-box p { color: var(--muted); max-width: 520px; margin-bottom: 8px; }

/* Booking Form */
.booking-card { max-width: 760px; margin: 0 auto; display: flex; flex-direction: column; gap: 16px; }
.booking-grid { display: grid; grid-template-columns: 1fr; gap: 12px; }
@media (min-width: 620px) { .booking-grid { grid-template-columns: 1fr 1fr; } }
.bf-field { display: flex; flex-direction: column; gap: 6px; }
.bf-field label { font-size: 12.5px; font-weight: 700; color: var(--muted); }
.bf-field input, .bf-field select {
  background: var(--bg);
  border: 1px solid var(--border-strong);
  border-radius: 12px;
  padding: 11px 13px;
  color: var(--text);
  font-size: 14px;
  outline: none;
}
.slot-pills { display: flex; flex-wrap: wrap; gap: 8px; }
.slot-pill {
  padding: 9px 14px;
  border-radius: 11px;
  border: 1px solid var(--border-strong);
  background: var(--bg);
  color: var(--text);
  font-weight: 700;
  font-size: 13px;
  cursor: pointer;
}
.slot-pill.active { background: var(--primary); color: var(--on-primary); border-color: var(--primary); }

/* BioLink Stack */
.biolink-stack { max-width: 520px; display: flex; flex-direction: column; gap: 12px; }
.biolink-btn {
  display: flex;
  align-items: center;
  gap: 14px;
  padding: 15px 18px;
  border-radius: 16px;
  background: var(--surface);
  border: 1px solid var(--border-strong);
  transition: transform 0.2s ease, border-color 0.2s ease;
}
.biolink-btn:hover { transform: translateY(-2px); border-color: var(--primary); }
.biolink-btn.highlight {
  background: linear-gradient(135deg, var(--primary), var(--secondary));
  color: var(--on-primary);
  border-color: transparent;
  box-shadow: 0 10px 28px rgba(var(--primary-rgb), 0.35);
}
.bl-ico { font-size: 24px; }
.bl-text { flex: 1; display: flex; flex-direction: column; }
.bl-text small { opacity: 0.78; font-size: 12px; }
.bl-arr { font-weight: 800; font-size: 16px; }
"""
    return b_html, css, js
