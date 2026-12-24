#!/usr/bin/env python3
"""
J.A.R.V.I.S. Super Studio - 9 Estilos de Hero (Primeira Dobra)
- hero_impact: centralizado de alto impacto com métricas rápidas
- hero_split: texto + card visual / preview interativo lado a lado
- hero_store_cover: capa de cardápio/delivery com logo, avaliação, status e entrega
- hero_bento: hero com bento cards de destaque imediato
- hero_editorial: luxo minimalista com tipografia dramática
- hero_lead_capture: hero com mini-formulário de orçamento direto pro WhatsApp
- hero_app_mockup: hero com mockup de celular 3D em CSS puro
- hero_fullscreen: tela cheia imersiva com indicador de scroll
- hero_biolink: topo centralizado estilo BioLink Pro para Instagram/TikTok
"""

import html
import json
from typing import Any, Dict, Tuple


def _wa_url(blueprint: Dict[str, Any], msg: str = "") -> str:
    wa = blueprint.get("whatsapp") or ""
    if msg:
        import urllib.parse
        q = urllib.parse.quote(msg)
        return f"https://wa.me/{wa}?text={q}" if wa else f"https://wa.me/?text={q}"
    return f"https://wa.me/{wa}" if wa else "#contato"


def render_hero(
    block_id: str,
    data: Dict[str, Any],
    blueprint: Dict[str, Any],
    theme: Dict[str, Any],
) -> Tuple[str, str, str]:
    brand = html.escape(str(blueprint.get("name") or "Marca"))
    badge = html.escape(str(data.get("badge") or blueprint.get("eyebrow") or "Experiência Premium"))
    headline = html.escape(str(data.get("headline") or blueprint.get("name") or "Transforme sua presença digital"))
    subheadline = html.escape(str(data.get("subheadline") or blueprint.get("tagline") or "Qualidade, rapidez e atendimento direto pelo WhatsApp."))
    cta_primary = html.escape(str(data.get("cta_primary") or ("Ver Cardápio" if blueprint.get("type") == "cardapio" else "Começar Agora")))
    cta_primary_href = html.escape(str(data.get("cta_primary_href") or ("#cardapio" if blueprint.get("type") == "cardapio" else _wa_url(blueprint, f"Olá {blueprint.get('name', '')}! Quero saber mais."))))
    cta_secondary = html.escape(str(data.get("cta_secondary") or "Falar no WhatsApp"))
    cta_secondary_href = html.escape(str(data.get("cta_secondary_href") or _wa_url(blueprint)))
    emoji = html.escape(str(data.get("emoji") or "✨"))
    highlights = data.get("highlights") if isinstance(data.get("highlights"), list) else [
        {"value": "4.9★", "label": "Avaliação dos clientes"},
        {"value": "100%", "label": "Atendimento dedicado"},
        {"value": "Rápido", "label": "Resposta no WhatsApp"},
    ]
    p_target = ' target="_blank" rel="noopener"' if cta_primary_href.startswith("http") else ""
    s_target = ' target="_blank" rel="noopener"' if cta_secondary_href.startswith("http") else ""

    hero_js = ""

    logo_src = html.escape(str(blueprint.get("logo") or data.get("logo") or ""))
    cover_src = html.escape(str(blueprint.get("cover_image") or data.get("cover_image") or ""))

    if block_id == "hero_store_cover":
        rating = html.escape(str(data.get("rating") or "4.9"))
        reviews_count = html.escape(str(data.get("reviews_count") or "320+ avaliações"))
        address = html.escape(str(data.get("address") or "Entrega rápida na sua região"))
        hours = html.escape(str(data.get("hours") or "Seg a Dom • 18h às 23h30"))
        letter = html.escape((brand[:1] or "J").upper())
        avatar_inner = (
            f'<img src="{logo_src}" alt="{brand}" style="width:100%;height:100%;object-fit:cover;border-radius:20px;" />'
            if logo_src else (emoji if emoji != "✨" else letter)
        )
        banner_style = (
            f' style="background-image:linear-gradient(180deg, rgba(0,0,0,0.18), var(--bg)), url(\'{cover_src}\');background-size:cover;background-position:center;"'
            if cover_src else ""
        )
        h_html = f"""
<section class="hero-store-cover">
  <div class="store-banner-art"{banner_style}></div>
  <div class="container">
    <div class="store-profile-card s-card" data-reveal="zoom">
      <div class="store-avatar">{avatar_inner}</div>
      <div class="store-profile-info">
        <div class="store-badges-row">
          <span class="tag-pill green">● Aberto agora</span>
          <span class="tag-pill">★ {rating} ({reviews_count})</span>
        </div>
        <h1>{headline}</h1>
        <p class="hero-sub">{subheadline}</p>
        <div class="store-details-row">
          <span>📍 {address}</span>
          <span>🕒 {hours}</span>
        </div>
      </div>
      <div class="store-profile-cta">
        <a class="btn btn-primary" href="#cardapio">{cta_primary} ↓</a>
      </div>
    </div>
  </div>
</section>"""

    elif block_id == "hero_split":
        card_title = html.escape(str(data.get("card_title") or "Destaque da Semana"))
        card_points = data.get("card_points") if isinstance(data.get("card_points"), list) else [
            "Atendimento personalizado e rápido",
            "Qualidade garantida do início ao fim",
            "Agendamento ou pedido direto no WhatsApp",
        ]
        pts_html = "".join(f'<li><span class="chk-dot">✓</span>{html.escape(str(p))}</li>' for p in card_points[:4])
        cover_tag = (
            f'<img src="{cover_src}" alt="{brand}" style="width:100%;height:190px;object-fit:cover;border-radius:14px;margin-bottom:14px;" />'
            if cover_src else ""
        )
        h_html = f"""
<section class="section hero-section hero-split">
  <div class="container hero-split-grid">
    <div class="hero-copy" data-reveal="left">
      <span class="eyebrow">{badge}</span>
      <h1 class="hero-h1">{headline}</h1>
      <p class="hero-sub">{subheadline}</p>
      <div class="hero-actions">
        <a class="btn btn-primary" href="{cta_primary_href}"{p_target}>{cta_primary}</a>
        <a class="btn btn-outline" href="{cta_secondary_href}"{s_target}>{cta_secondary}</a>
      </div>
    </div>
    <div class="hero-visual-card s-card" data-tilt data-reveal="right">
      {cover_tag}
      <div class="hv-top">
        <span class="hv-emoji">{f'<img src="{logo_src}" style="width:42px;height:42px;border-radius:12px;object-fit:cover;" />' if logo_src else emoji}</span>
        <span class="tag-pill green">Online agora</span>
      </div>
      <h3>{card_title}</h3>
      <ul class="hv-list">{pts_html}</ul>
      <div class="hv-metrics">
        {"".join(f'<div><strong>{html.escape(str(m.get("value","")))}</strong><span>{html.escape(str(m.get("label","")))}</span></div>' for m in highlights[:3] if isinstance(m, dict))}
      </div>
    </div>
  </div>
</section>"""

    elif block_id == "hero_bento":
        bento_cards = "".join(
            f'<div class="s-card hb-mini" data-reveal style="--delay:{(i+1)*80}ms">'
            f'<strong>{html.escape(str(m.get("value","")))}</strong>'
            f'<span>{html.escape(str(m.get("label","")))}</span></div>'
            for i, m in enumerate(highlights[:3]) if isinstance(m, dict)
        )
        h_html = f"""
<section class="section hero-section hero-bento">
  <div class="container hero-bento-grid">
    <div class="s-card hb-main" data-reveal>
      <span class="eyebrow">{badge}</span>
      <h1 class="hero-h1">{headline}</h1>
      <p class="hero-sub">{subheadline}</p>
      <div class="hero-actions">
        <a class="btn btn-primary" href="{cta_primary_href}"{p_target}>{cta_primary}</a>
        <a class="btn btn-outline" href="{cta_secondary_href}"{s_target}>{cta_secondary}</a>
      </div>
    </div>
    <div class="hb-side">{bento_cards}</div>
  </div>
</section>"""

    elif block_id == "hero_editorial":
        h_html = f"""
<section class="section hero-section hero-editorial">
  <div class="container hero-editorial-wrap" data-reveal>
    <span class="eyebrow">{badge}</span>
    <h1 class="hero-h1 editorial-title">{headline}</h1>
    <div class="editorial-divider"></div>
    <p class="hero-sub">{subheadline}</p>
    <div class="hero-actions center">
      <a class="btn btn-primary" href="{cta_primary_href}"{p_target}>{cta_primary}</a>
      <a class="btn btn-outline" href="{cta_secondary_href}"{s_target}>{cta_secondary}</a>
    </div>
  </div>
</section>"""

    elif block_id == "hero_lead_capture":
        wa_num = json.dumps(str(blueprint.get("whatsapp") or "")).replace("</", "<\\/")
        b_name = json.dumps(str(blueprint.get("name") or "Empresa")).replace("</", "<\\/")
        h_html = f"""
<section class="section hero-section hero-split">
  <div class="container hero-split-grid">
    <div class="hero-copy" data-reveal="left">
      <span class="eyebrow">{badge}</span>
      <h1 class="hero-h1">{headline}</h1>
      <p class="hero-sub">{subheadline}</p>
      <div class="hero-metrics-inline">
        {"".join(f'<div class="hmi-item"><strong>{html.escape(str(m.get("value","")))}</strong><span>{html.escape(str(m.get("label","")))}</span></div>' for m in highlights[:3] if isinstance(m, dict))}
      </div>
    </div>
    <form class="s-card hero-lead-form" id="heroLeadForm" data-reveal="right">
      <h3>Solicite seu orçamento rápido</h3>
      <p class="muted-small">Resposta rápida diretamente no WhatsApp.</p>
      <input type="text" id="hlName" placeholder="Seu nome" required />
      <input type="text" id="hlNeed" placeholder="O que você precisa?" required />
      <button type="submit" class="btn btn-primary full-w">📲 {cta_primary}</button>
    </form>
  </div>
</section>"""
        hero_js = f"""
(function initHeroLeadForm() {{
  const form = document.getElementById("heroLeadForm");
  if (!form) return;
  form.addEventListener("submit", (e) => {{
    e.preventDefault();
    const n = document.getElementById("hlName").value.trim();
    const need = document.getElementById("hlNeed").value.trim();
    const wa = {wa_num};
    const msg = encodeURIComponent(`Olá ${{ {b_name} }}! Meu nome é ${{n}}. Gostaria de orçamento para: ${{need}}`);
    window.open(wa ? `https://wa.me/${{wa}}?text=${{msg}}` : `https://wa.me/?text=${{msg}}`, "_blank");
  }});
}})();
"""

    elif block_id == "hero_app_mockup":
        h_html = f"""
<section class="section hero-section hero-split">
  <div class="container hero-split-grid">
    <div class="hero-copy" data-reveal="left">
      <span class="eyebrow">{badge}</span>
      <h1 class="hero-h1">{headline}</h1>
      <p class="hero-sub">{subheadline}</p>
      <div class="hero-actions">
        <a class="btn btn-primary" href="{cta_primary_href}"{p_target}>{cta_primary}</a>
        <a class="btn btn-outline" href="{cta_secondary_href}"{s_target}>{cta_secondary}</a>
      </div>
    </div>
    <div class="phone-mockup-wrap" data-reveal="right">
      <div class="phone-frame">
        <div class="phone-notch"></div>
        <div class="phone-screen">
          <div class="ps-top"><span class="tag-pill green">● Live</span><span>{emoji}</span></div>
          <h4>{brand}</h4>
          <p>{subheadline[:75]}</p>
          <div class="ps-cards">
            {"".join(f'<div class="ps-row"><span>{html.escape(str(m.get("label","")))}</span><strong>{html.escape(str(m.get("value","")))}</strong></div>' for m in highlights[:3] if isinstance(m, dict))}
          </div>
          <div class="ps-btn">{cta_primary}</div>
        </div>
      </div>
    </div>
  </div>
</section>"""

    elif block_id == "hero_fullscreen":
        h_html = f"""
<section class="hero-fullscreen">
  <div class="container hero-center-wrap" data-reveal="zoom">
    <span class="eyebrow">{badge}</span>
    <h1 class="hero-h1">{headline}</h1>
    <p class="hero-sub">{subheadline}</p>
    <div class="hero-actions center">
      <a class="btn btn-primary" href="{cta_primary_href}"{p_target}>{cta_primary}</a>
      <a class="btn btn-outline" href="{cta_secondary_href}"{s_target}>{cta_secondary}</a>
    </div>
    <a href="#conteudo-principal" class="scroll-cue" aria-label="Rolar para baixo">↓</a>
  </div>
</section>
<div id="conteudo-principal"></div>"""

    elif block_id == "hero_biolink":
        handle = html.escape(str(data.get("handle") or f"@{blueprint.get('slug', 'oficial')}"))
        bio_av = (
            f'<img src="{logo_src}" alt="{brand}" style="width:100%;height:100%;object-fit:cover;border-radius:50%;" />'
            if logo_src else emoji
        )
        h_html = f"""
<section class="hero-biolink">
  <div class="container biolink-head" data-reveal="zoom">
    <div class="biolink-avatar">{bio_av}</div>
    <h1>{headline}</h1>
    <span class="biolink-handle">{handle}</span>
    <p class="hero-sub">{subheadline}</p>
  </div>
</section>"""

    else:  # hero_impact (default)
        metrics_html = "".join(
            f'<div class="hm-box"><strong>{html.escape(str(m.get("value","")))}</strong><span>{html.escape(str(m.get("label","")))}</span></div>'
            for m in highlights[:3] if isinstance(m, dict)
        )
        h_html = f"""
<section class="section hero-section hero-impact">
  <div class="container hero-center-wrap" data-reveal>
    <span class="eyebrow">{badge}</span>
    <h1 class="hero-h1">{headline}</h1>
    <p class="hero-sub">{subheadline}</p>
    <div class="hero-actions center">
      <a class="btn btn-primary" href="{cta_primary_href}"{p_target}>{cta_primary}</a>
      <a class="btn btn-outline" href="{cta_secondary_href}"{s_target}>{cta_secondary}</a>
    </div>
    <div class="hero-metrics-bar">{metrics_html}</div>
  </div>
</section>"""

    hero_css = """
/* === Heroes (9 estilos responsivos) === */
.hero-section { padding-block: clamp(44px, 8vw, 96px); }
.hero-center-wrap {
  max-width: 820px;
  text-align: center;
  display: flex;
  flex-direction: column;
  align-items: center;
}
.hero-h1 {
  font-size: clamp(30px, 6.2vw, 60px);
  font-weight: 800;
  line-height: 1.08;
  margin-bottom: 16px;
  background: linear-gradient(135deg, var(--text) 30%, var(--primary) 100%);
  -webkit-background-clip: text;
  -webkit-text-fill-color: transparent;
}
.hero-sub {
  font-size: clamp(15px, 2vw, 18.5px);
  color: var(--muted);
  max-width: 600px;
  margin-bottom: 26px;
}
.hero-actions {
  display: flex;
  flex-wrap: wrap;
  gap: 12px;
}
.hero-actions.center { justify-content: center; }

.hero-metrics-bar {
  margin-top: 34px;
  display: grid;
  grid-template-columns: repeat(3, minmax(0, 1fr));
  gap: 12px;
  width: 100%;
  max-width: 620px;
}
.hm-box {
  background: var(--surface);
  border: 1px solid var(--border);
  border-radius: 16px;
  padding: 14px 10px;
  display: flex;
  flex-direction: column;
  gap: 2px;
}
.hm-box strong { font-size: clamp(17px, 2.6vw, 24px); color: var(--primary); font-family: var(--font-heading); }
.hm-box span { font-size: 11.5px; color: var(--muted); }

/* Split Hero */
.hero-split-grid {
  display: grid;
  grid-template-columns: 1fr;
  gap: clamp(24px, 4vw, 44px);
  align-items: center;
}
@media (min-width: 860px) {
  .hero-split-grid { grid-template-columns: 1.15fr 0.85fr; }
}
.hv-top { display: flex; justify-content: space-between; align-items: center; margin-bottom: 12px; }
.hv-emoji { font-size: 38px; }
.hv-list { list-style: none; display: flex; flex-direction: column; gap: 10px; margin: 14px 0 18px; }
.hv-list li { display: flex; align-items: center; gap: 10px; font-size: 14px; color: var(--muted); }
.chk-dot {
  width: 22px;
  height: 22px;
  border-radius: 50%;
  background: rgba(var(--primary-rgb), 0.16);
  color: var(--primary);
  display: grid;
  place-items: center;
  font-size: 12px;
  font-weight: 800;
  flex-shrink: 0;
}
.hv-metrics {
  display: grid;
  grid-template-columns: repeat(3, 1fr);
  gap: 8px;
  padding-top: 14px;
  border-top: 1px solid var(--border);
}
.hv-metrics strong { display: block; color: var(--primary); font-size: 16px; }
.hv-metrics span { font-size: 11px; color: var(--muted); }

/* Store Cover Hero */
.hero-store-cover { padding-bottom: 16px; }
.store-banner-art {
  height: clamp(110px, 20vw, 180px);
  background: linear-gradient(125deg, rgba(var(--primary-rgb), 0.42), rgba(var(--secondary-rgb), 0.34), var(--bg));
  border-bottom: 1px solid var(--border);
}
.store-profile-card {
  margin-top: -54px;
  display: flex;
  flex-direction: column;
  gap: 16px;
}
@media (min-width: 780px) {
  .store-profile-card { flex-direction: row; align-items: center; }
}
.store-avatar {
  width: 74px;
  height: 74px;
  border-radius: 20px;
  background: linear-gradient(135deg, var(--primary), var(--secondary));
  color: var(--on-primary);
  display: grid;
  place-items: center;
  font-size: 34px;
  font-weight: 900;
  flex-shrink: 0;
  box-shadow: 0 10px 26px rgba(var(--primary-rgb), 0.35);
}
.store-profile-info { flex: 1; min-width: 0; }
.store-profile-info h1 { font-size: clamp(24px, 4vw, 34px); margin: 8px 0 6px; }
.store-profile-info .hero-sub { margin-bottom: 10px; font-size: 14.5px; }
.store-badges-row, .store-details-row { display: flex; flex-wrap: wrap; gap: 10px; font-size: 12.5px; color: var(--muted); }

/* Bento Hero */
.hero-bento-grid { display: grid; grid-template-columns: 1fr; gap: 16px; }
@media (min-width: 860px) {
  .hero-bento-grid { grid-template-columns: 1.55fr 0.75fr; }
}
.hb-main { padding: clamp(24px, 4vw, 44px); }
.hb-side { display: grid; grid-template-columns: repeat(auto-fit, minmax(140px, 1fr)); gap: 14px; }
@media (min-width: 860px) { .hb-side { grid-template-columns: 1fr; } }
.hb-mini { display: flex; flex-direction: column; justify-content: center; gap: 4px; }
.hb-mini strong { font-size: clamp(22px, 3vw, 30px); color: var(--primary); font-family: var(--font-heading); }
.hb-mini span { font-size: 13px; color: var(--muted); }

/* Editorial Hero */
.hero-editorial-wrap { max-width: 760px; text-align: center; display: flex; flex-direction: column; align-items: center; }
.editorial-title { letter-spacing: -0.03em; }
.editorial-divider { width: 72px; height: 2px; background: var(--primary); margin: 8px 0 18px; }

/* Lead Capture */
.hero-lead-form { display: flex; flex-direction: column; gap: 12px; }
.hero-lead-form input {
  width: 100%;
  background: var(--bg);
  border: 1px solid var(--border-strong);
  border-radius: 12px;
  padding: 12px 14px;
  color: var(--text);
  font-size: 14.5px;
  outline: none;
}
.hero-lead-form input:focus { border-color: var(--primary); }
.muted-small { font-size: 13px; color: var(--muted); }
.hero-metrics-inline { display: flex; flex-wrap: wrap; gap: 18px; margin-top: 8px; }
.hmi-item strong { display: block; color: var(--primary); font-size: 20px; }
.hmi-item span { font-size: 12px; color: var(--muted); }

/* Phone Mockup */
.phone-mockup-wrap { display: flex; justify-content: center; }
.phone-frame {
  width: min(290px, 85vw);
  border-radius: 36px;
  padding: 12px;
  background: linear-gradient(145deg, rgba(var(--primary-rgb), 0.35), var(--surface));
  border: 2px solid var(--border-strong);
  box-shadow: 0 26px 60px rgba(0,0,0,0.45);
}
.phone-notch { width: 96px; height: 14px; border-radius: 99px; background: var(--bg); margin: 0 auto 10px; }
.phone-screen {
  background: var(--bg);
  border-radius: 26px;
  padding: 18px;
  display: flex;
  flex-direction: column;
  gap: 12px;
}
.ps-top { display: flex; justify-content: space-between; align-items: center; }
.ps-cards { display: flex; flex-direction: column; gap: 8px; }
.ps-row {
  display: flex;
  justify-content: space-between;
  padding: 9px 11px;
  border-radius: 10px;
  background: var(--surface);
  border: 1px solid var(--border);
  font-size: 12.5px;
}
.ps-row strong { color: var(--primary); }
.ps-btn {
  text-align: center;
  padding: 10px;
  border-radius: 12px;
  background: var(--primary);
  color: var(--on-primary);
  font-weight: 800;
  font-size: 13px;
}

/* Fullscreen Hero */
.hero-fullscreen {
  min-height: calc(100svh - 64px);
  display: grid;
  place-items: center;
  padding-block: 48px;
}
.scroll-cue {
  margin-top: 34px;
  width: 40px;
  height: 40px;
  border-radius: 50%;
  border: 1px solid var(--border-strong);
  display: grid;
  place-items: center;
  color: var(--primary);
  animation: heroBounce 2s ease-in-out infinite;
}
@keyframes heroBounce { 0%, 100% { transform: translateY(0); } 50% { transform: translateY(6px); } }

/* BioLink Hero */
.hero-biolink { padding: 48px 0 18px; }
.biolink-head { max-width: 520px; text-align: center; display: flex; flex-direction: column; align-items: center; gap: 8px; }
.biolink-avatar {
  width: 92px;
  height: 92px;
  border-radius: 50%;
  background: linear-gradient(135deg, var(--primary), var(--secondary));
  color: var(--on-primary);
  display: grid;
  place-items: center;
  font-size: 40px;
  box-shadow: 0 12px 34px rgba(var(--primary-rgb), 0.42);
  margin-bottom: 6px;
}
.biolink-handle { font-size: 13px; color: var(--primary); font-weight: 700; }
"""
    return h_html, hero_css, hero_js
