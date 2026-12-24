#!/usr/bin/env python3
"""
J.A.R.V.I.S. Super Studio - Blocos de Prova Social, Conteúdo & Localização
Blocos:
- logo_marquee, testimonials, google_reviews, gallery_portfolio (com filtro + Lightbox),
  team_grid, about_story, faq_accordion, location_hours
"""

import html
import urllib.parse
from typing import Any, Dict, Tuple


def render_social_block(
    block_id: str,
    data: Dict[str, Any],
    blueprint: Dict[str, Any],
    theme: Dict[str, Any],
    section_index: int = 0,
) -> Tuple[str, str, str]:
    eyebrow = html.escape(str(data.get("eyebrow") or "Confiança"))
    title = html.escape(str(data.get("title") or ""))
    subtitle = html.escape(str(data.get("subtitle") or ""))
    js = ""

    if block_id == "logo_marquee":
        logos = data.get("logos") if isinstance(data.get("logos"), list) and data.get("logos") else [
            "Qualidade Premium", "Atendimento 5★", "Entrega Garantida", "Pagamento via Pix", "Satisfação Comprovada"
        ]
        pills = "".join(f'<span class="marquee-pill">✦ {html.escape(str(x))}</span>' for x in logos)
        b_html = f"""
<section class="marquee-strip" aria-label="Destaques">
  <div class="marquee-track">{pills}{pills}</div>
</section>"""

    elif block_id == "testimonials":
        items = data.get("items") if isinstance(data.get("items"), list) else []
        cards = []
        for i, t in enumerate(items):
            if not isinstance(t, dict):
                continue
            author = html.escape(str(t.get("author") or "Cliente"))
            role = html.escape(str(t.get("role") or "Cliente verificado"))
            text = html.escape(str(t.get("text") or ""))
            stars = "★" * max(1, min(5, int(t.get("stars", 5))))
            initial = html.escape((author[:1] or "C").upper())
            cards.append(f"""
            <article class="s-card test-card" data-reveal style="--delay:{i*75}ms">
              <div class="test-stars">{stars}</div>
              <p class="test-quote">“{text}”</p>
              <div class="test-author">
                <span class="test-av">{initial}</span>
                <div><strong>{author}</strong><span>{role}</span></div>
              </div>
            </article>""")
        b_html = f"""
<section class="section" id="depoimentos">
  <div class="container">
    <div class="section-head" data-reveal>
      <span class="eyebrow">{eyebrow or "Avaliações"}</span>
      <h2 class="section-title">{title or "O que dizem nossos clientes"}</h2>
      {f'<p class="section-sub">{subtitle}</p>' if subtitle else ''}
    </div>
    <div class="grid-auto cols-3">{"".join(cards)}</div>
  </div>
</section>"""

    elif block_id == "google_reviews":
        score = html.escape(str(data.get("score") or "4.9"))
        total = html.escape(str(data.get("total") or "280+ avaliações no Google"))
        bars = [(5, 92), (4, 6), (3, 2), (2, 0), (1, 0)]
        bars_html = "".join(
            f'<div class="gr-bar-row"><span>{s}★</span><div class="gr-track"><div class="gr-fill" style="width:{pct}%"></div></div><span>{pct}%</span></div>'
            for s, pct in bars
        )
        b_html = f"""
<section class="section compact-sec">
  <div class="container">
    <div class="s-card google-rev-card" data-reveal="zoom">
      <div class="gr-left">
        <span class="tag-pill green">Google Verificado</span>
        <div class="gr-score">{score}</div>
        <div class="test-stars">★★★★★</div>
        <p class="muted-small">{total}</p>
      </div>
      <div class="gr-right">{bars_html}</div>
    </div>
  </div>
</section>"""

    elif block_id == "gallery_portfolio":
        items = data.get("items") if isinstance(data.get("items"), list) else []
        cats = []
        for it in items:
            if isinstance(it, dict) and it.get("category") and it["category"] not in cats:
                cats.append(str(it["category"]))
        filter_html = (
            '<div class="gal-filters" id="galFilters">'
            '<button type="button" class="qf-btn active" data-gcat="ALL">Todos</button>'
            + "".join(f'<button type="button" class="qf-btn" data-gcat="{html.escape(c)}">{html.escape(c)}</button>' for c in cats)
            + '</div>'
            if len(cats) > 1 else ""
        )
        cards = []
        for i, it in enumerate(items):
            if not isinstance(it, dict):
                continue
            gtitle = html.escape(str(it.get("title") or f"Projeto {i+1}"))
            gcat = html.escape(str(it.get("category") or "Destaque"))
            gdesc = html.escape(str(it.get("desc") or ""))
            gemoji = html.escape(str(it.get("emoji") or "🎨"))
            gimg = html.escape(str(it.get("image") or ""))
            vis = f'<img src="{gimg}" alt="{gtitle}" loading="lazy" />' if gimg else f'<span>{gemoji}</span>'
            cards.append(f"""
            <article class="s-card gal-card" data-gitem-cat="{gcat}" data-gtitle="{gtitle}" data-gdesc="{gdesc}" data-gemoji="{gemoji}" data-gimg="{gimg}" data-reveal style="--delay:{i*60}ms">
              <div class="gal-thumb">{vis}</div>
              <span class="tag-pill">{gcat}</span>
              <h3>{gtitle}</h3>
              <p>{gdesc}</p>
            </article>""")
        b_html = f"""
<section class="section" id="galeria">
  <div class="container">
    <div class="section-head" data-reveal>
      <span class="eyebrow">{eyebrow or "Portfólio"}</span>
      <h2 class="section-title">{title or "Trabalhos em Destaque"}</h2>
      {f'<p class="section-sub">{subtitle}</p>' if subtitle else ''}
      {filter_html}
    </div>
    <div class="grid-auto cols-3" id="galGrid">{"".join(cards)}</div>
  </div>
  <div class="studio-modal-backdrop" id="galLightbox" aria-hidden="true">
    <div class="studio-modal" style="padding:20px;gap:12px;">
      <button type="button" class="modal-close-x" id="galLbClose" aria-label="Fechar">✕</button>
      <div class="gal-thumb" id="galLbVisual" style="height:200px;font-size:64px;"></div>
      <h3 id="galLbTitle"></h3>
      <p id="galLbDesc" class="muted-small"></p>
    </div>
  </div>
</section>"""
        js = """
(function initGallery() {
  const filters = document.getElementById("galFilters");
  const grid = document.getElementById("galGrid");
  const lb = document.getElementById("galLightbox");
  if (filters && grid) {
    filters.addEventListener("click", (e) => {
      const btn = e.target.closest("[data-gcat]");
      if (!btn) return;
      const cat = btn.dataset.gcat;
      filters.querySelectorAll(".qf-btn").forEach((b) => b.classList.toggle("active", b === btn));
      grid.querySelectorAll(".gal-card").forEach((c) => {
        c.style.display = cat === "ALL" || c.dataset.gitemCat === cat ? "" : "none";
      });
    });
  }
  if (grid && lb) {
    grid.addEventListener("click", (e) => {
      const card = e.target.closest(".gal-card");
      if (!card) return;
      document.getElementById("galLbTitle").textContent = card.dataset.gtitle || "";
      document.getElementById("galLbDesc").textContent = card.dataset.gdesc || "";
      const vis = document.getElementById("galLbVisual");
      vis.innerHTML = card.dataset.gimg ? `<img src="${card.dataset.gimg}" />` : `<span>${card.dataset.gemoji || "✨"}</span>`;
      lb.classList.add("open");
    });
    const close = () => lb.classList.remove("open");
    document.getElementById("galLbClose")?.addEventListener("click", close);
    lb.addEventListener("click", (e) => { if (e.target === lb) close(); });
  }
})();
"""

    elif block_id == "team_grid":
        members = data.get("members") if isinstance(data.get("members"), list) else []
        cards = "".join(
            f'<article class="s-card team-card" data-reveal style="--delay:{i*70}ms">'
            f'<div class="team-av">{html.escape(str(m.get("emoji") or (str(m.get("name","A"))[:1].upper())))}</div>'
            f'<h3>{html.escape(str(m.get("name","")))}</h3>'
            f'<span class="tag-pill">{html.escape(str(m.get("role","")))}</span>'
            f'<p>{html.escape(str(m.get("bio","")))}</p></article>'
            for i, m in enumerate(members) if isinstance(m, dict)
        )
        b_html = f"""
<section class="section">
  <div class="container">
    <div class="section-head" data-reveal>
      <span class="eyebrow">{eyebrow or "Equipe"}</span>
      <h2 class="section-title">{title or "Quem faz acontecer"}</h2>
    </div>
    <div class="grid-auto cols-3">{cards}</div>
  </div>
</section>"""

    elif block_id == "about_story":
        story = html.escape(str(data.get("story") or blueprint.get("description") or "Nascemos com o propósito de entregar qualidade impecável e um atendimento próximo de verdade."))
        stats = data.get("stats") if isinstance(data.get("stats"), list) else [
            {"num": 5, "suffix": "+", "label": "Anos de experiência"},
            {"num": 1200, "suffix": "+", "label": "Clientes atendidos"},
            {"num": 99, "suffix": "%", "label": "Satisfação"},
        ]
        st_html = "".join(
            f'<div class="s-card about-stat"><strong data-count-to="{s.get("num", 100)}" data-suffix="{html.escape(str(s.get("suffix","")))}">0</strong><span>{html.escape(str(s.get("label","")))}</span></div>'
            for s in stats[:3] if isinstance(s, dict)
        )
        b_html = f"""
<section class="section" id="sobre">
  <div class="container about-grid">
    <div data-reveal="left">
      <span class="eyebrow">{eyebrow or "Nossa História"}</span>
      <h2 class="section-title">{title or f"Sobre {html.escape(str(blueprint.get('name','Nós')))}"}</h2>
      <p class="section-sub">{story}</p>
    </div>
    <div class="about-stats-grid" data-reveal="right">{st_html}</div>
  </div>
</section>"""

    elif block_id == "faq_accordion":
        items = data.get("items") if isinstance(data.get("items"), list) else []
        rows = "".join(
            f'<details class="s-card faq-item" data-reveal style="--delay:{i*55}ms">'
            f'<summary><span>{html.escape(str(f.get("q") or f.get("question") or ""))}</span><span class="faq-plus">+</span></summary>'
            f'<p>{html.escape(str(f.get("a") or f.get("answer") or ""))}</p></details>'
            for i, f in enumerate(items) if isinstance(f, dict)
        )
        b_html = f"""
<section class="section" id="faq">
  <div class="container">
    <div class="section-head" data-reveal>
      <span class="eyebrow">{eyebrow or "FAQ"}</span>
      <h2 class="section-title">{title or "Perguntas Frequentes"}</h2>
    </div>
    <div class="faq-stack">{rows}</div>
  </div>
</section>"""

    elif block_id == "location_hours":
        address = html.escape(str(data.get("address") or "Atendimento local e delivery na região"))
        hours = data.get("hours") if isinstance(data.get("hours"), list) else [
            "Segunda a Sexta: 09h às 19h",
            "Sábado: 09h às 18h",
            "Domingo: Consulte no WhatsApp",
        ]
        wa = blueprint.get("whatsapp") or ""
        maps_q = urllib.parse.quote(str(data.get("address") or blueprint.get("name") or "Brasil"))
        hrs_html = "".join(f'<li>🕒 {html.escape(str(h))}</li>' for h in hours)
        b_html = f"""
<section class="section" id="contato">
  <div class="container">
    <div class="section-head" data-reveal>
      <span class="eyebrow">{eyebrow or "Localização & Horários"}</span>
      <h2 class="section-title">{title or "Onde nos encontrar"}</h2>
    </div>
    <div class="grid-auto cols-2">
      <div class="s-card loc-card" data-reveal="left">
        <h3>📍 Endereço & Contato</h3>
        <p class="loc-addr">{address}</p>
        <div class="hero-actions" style="margin-top:16px;">
          <a class="btn btn-primary btn-sm" href="{f'https://wa.me/{wa}' if wa else 'https://wa.me/?text=Ol%C3%A1!%20Gostaria%20de%20mais%20informa%C3%A7%C3%B5es.'}" target="_blank" rel="noopener">📲 WhatsApp</a>
          <a class="btn btn-outline btn-sm" href="https://www.google.com/maps/search/?api=1&query={maps_q}" target="_blank" rel="noopener">🗺️ Abrir no Maps</a>
        </div>
      </div>
      <div class="s-card loc-card" data-reveal="right">
        <h3>🕒 Horário de Funcionamento</h3>
        <ul class="loc-hours">{hrs_html}</ul>
      </div>
    </div>
  </div>
</section>"""
    else:
        return "", "", ""

    css = """
/* === Social Proof, Portfolio, FAQ & Location === */
.marquee-strip {
  overflow: hidden;
  border-block: 1px solid var(--border);
  background: var(--surface);
  padding: 13px 0;
}
.marquee-track {
  display: flex;
  gap: 28px;
  width: max-content;
  animation: studioMarquee 24s linear infinite;
}
.marquee-pill { font-size: 13px; font-weight: 700; color: var(--muted); white-space: nowrap; }
@keyframes studioMarquee { from { transform: translateX(0); } to { transform: translateX(-50%); } }

.test-card { display: flex; flex-direction: column; gap: 12px; }
.test-stars { color: #f59e0b; letter-spacing: 2px; font-size: 15px; }
.test-quote { font-size: 14px; color: var(--text); flex: 1; }
.test-author { display: flex; align-items: center; gap: 10px; padding-top: 8px; border-top: 1px solid var(--border); }
.test-av {
  width: 36px; height: 36px; border-radius: 50%;
  background: rgba(var(--primary-rgb), 0.18); color: var(--primary);
  display: grid; place-items: center; font-weight: 800;
}
.test-author strong { display: block; font-size: 13.5px; }
.test-author span { font-size: 11.5px; color: var(--muted); }

.google-rev-card { display: grid; grid-template-columns: 1fr; gap: 20px; align-items: center; max-width: 780px; margin: 0 auto; }
@media (min-width: 640px) { .google-rev-card { grid-template-columns: 200px 1fr; } }
.gr-left { text-align: center; }
.gr-score { font-size: 48px; font-weight: 900; font-family: var(--font-heading); color: var(--primary); line-height: 1.1; margin-top: 6px; }
.gr-right { display: flex; flex-direction: column; gap: 8px; }
.gr-bar-row { display: grid; grid-template-columns: 28px 1fr 38px; align-items: center; gap: 10px; font-size: 12.5px; color: var(--muted); }
.gr-track { height: 8px; border-radius: 99px; background: var(--surface-2); overflow: hidden; }
.gr-fill { height: 100%; border-radius: 99px; background: var(--primary); }

.gal-filters { display: flex; flex-wrap: wrap; justify-content: center; gap: 8px; margin-top: 16px; }
.gal-card { cursor: pointer; display: flex; flex-direction: column; gap: 8px; }
.gal-thumb {
  height: 148px;
  border-radius: 12px;
  background: linear-gradient(135deg, rgba(var(--primary-rgb), 0.22), rgba(var(--secondary-rgb), 0.16));
  display: grid;
  place-items: center;
  font-size: 46px;
  overflow: hidden;
}
.gal-thumb img { width: 100%; height: 100%; object-fit: cover; }
.gal-card h3 { font-size: 17px; }
.gal-card p { font-size: 13.5px; color: var(--muted); }

.team-card { text-align: center; display: flex; flex-direction: column; align-items: center; gap: 8px; }
.team-av {
  width: 68px; height: 68px; border-radius: 50%;
  background: linear-gradient(135deg, var(--primary), var(--secondary));
  color: var(--on-primary); display: grid; place-items: center; font-size: 28px; font-weight: 800;
}
.team-card p { font-size: 13.5px; color: var(--muted); }

.about-grid { display: grid; grid-template-columns: 1fr; gap: 24px; align-items: center; }
@media (min-width: 820px) { .about-grid { grid-template-columns: 1.2fr 0.8fr; } }
.about-stats-grid { display: grid; grid-template-columns: repeat(3, minmax(0, 1fr)); gap: 12px; }
.about-stat { text-align: center; padding: 18px 10px; }
.about-stat strong { display: block; font-size: clamp(22px, 3vw, 32px); color: var(--primary); font-family: var(--font-heading); }
.about-stat span { font-size: 12px; color: var(--muted); }

.faq-stack { max-width: 780px; margin: 0 auto; display: flex; flex-direction: column; gap: 10px; }
.faq-item { padding: 16px 18px; }
.faq-item summary {
  list-style: none;
  display: flex;
  justify-content: space-between;
  align-items: center;
  gap: 12px;
  font-weight: 700;
  font-size: 15px;
  cursor: pointer;
}
.faq-item summary::-webkit-details-marker { display: none; }
.faq-plus { color: var(--primary); font-size: 20px; transition: transform 0.2s ease; }
.faq-item[open] .faq-plus { transform: rotate(45deg); }
.faq-item p { margin-top: 10px; font-size: 14px; color: var(--muted); padding-top: 10px; border-top: 1px solid var(--border); }

.loc-card h3 { font-size: 18px; margin-bottom: 10px; }
.loc-addr { color: var(--muted); font-size: 14.5px; }
.loc-hours { list-style: none; display: flex; flex-direction: column; gap: 8px; color: var(--muted); font-size: 14px; }
"""
    return b_html, css, js
