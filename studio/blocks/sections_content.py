#!/usr/bin/env python3
"""
J.A.R.V.I.S. Super Studio Neural - Blocos de Conteúdo, Agenda Pro & Eventos (Fase 5 - Bloco 4)
- gallery_lightbox_video: Galeria filtrável com Lightbox tela cheia + botão WhatsApp + vídeo
- blog_articles: Artigos / Dicas com busca e modal de leitura limpa com barra de progresso
- timeline_story: Linha do tempo visual da marca / projeto
- booking_pro: Agenda completa (Profissional -> Serviço -> Data -> Horário -> WhatsApp + Google Agenda)
- event_gifts_pix: Lista de Presentes com Pix Copia-e-Cola EMV + Álbum de Fotos
- biolink_media: BioLink Turbinado com mídia incorporada, Pix rápido e contato
"""

import html
import json
import urllib.parse
from typing import Any, Dict, Tuple


def render_content_block(
    block_id: str,
    data: Dict[str, Any],
    blueprint: Dict[str, Any],
    theme: Dict[str, Any],
    section_index: int = 0,
) -> Tuple[str, str, str]:
    eyebrow = html.escape(str(data.get("eyebrow") or "Conteúdo"))
    title = html.escape(str(data.get("title") or ""))
    subtitle = html.escape(str(data.get("subtitle") or ""))
    wa = str(blueprint.get("whatsapp") or "")
    brand = str(blueprint.get("name") or "Marca")
    pix_key = str(data.get("pix_key") or blueprint.get("pix_key") or "")
    js = ""

    if block_id == "gallery_lightbox_video":
        items = data.get("items") if isinstance(data.get("items"), list) and data.get("items") else [
            {"title": "Projeto Identidade Visual", "category": "Design", "desc": "Conceito premium criado sob medida.", "emoji": "🎨"},
            {"title": "Ensaio Editorial", "category": "Foto", "desc": "Iluminação cinematográfica e acabamento profissional.", "emoji": "📸"},
            {"title": "Campanha Digital", "category": "Vídeo", "desc": "Alta conversão para redes sociais e anúncios.", "emoji": "🎬"},
            {"title": "Transformação Completa", "category": "Destaque", "desc": "Resultado real aprovado pelos clientes.", "emoji": "✨"},
        ]
        video_url = str(data.get("video_url") or "").strip()
        embed_html = ""
        if video_url and ("youtube.com" in video_url or "youtu.be" in video_url):
            vid = video_url.split("v=")[-1].split("&")[0] if "v=" in video_url else video_url.rstrip("/").split("/")[-1]
            embed_html = f'<div class="s-card vid-frame"><iframe src="https://www.youtube.com/embed/{html.escape(vid)}" title="Vídeo" allowfullscreen loading="lazy"></iframe></div>'

        gid = f"glb_{section_index}"
        cfg = json.dumps({"items": items, "wa": wa, "brand": brand}, ensure_ascii=False).replace("</", "<\\/")
        b_html = f"""
<section class="section" id="galeria-pro">
  <div class="container">
    <div class="section-head" data-reveal>
      <span class="eyebrow">{eyebrow or "Portfólio Interativo"}</span>
      <h2 class="section-title">{title or "Galeria & Trabalhos Recentes"}</h2>
      <p class="section-sub">{subtitle or "Toque em qualquer item para ampliar e pedir um igual no WhatsApp."}</p>
    </div>
    {embed_html}
    <div class="cfc-cats" id="{gid}_cats" style="justify-content:center;margin-bottom:16px;"></div>
    <div class="grid-auto cols-3" id="{gid}_grid"></div>
    <div class="studio-modal-backdrop" id="{gid}_lb" aria-hidden="true">
      <div class="studio-modal" role="dialog" aria-modal="true">
        <button type="button" class="modal-close-x" id="{gid}_close">✕</button>
        <div class="modal-hero-visual" id="{gid}_vis"></div>
        <div class="modal-scroll-body">
          <h3 id="{gid}_t"></h3>
          <p class="modal-desc" id="{gid}_d"></p>
          <a class="btn btn-primary full-w" id="{gid}_wa" href="#" target="_blank" rel="noopener">📲 Quero um Igual no WhatsApp</a>
        </div>
      </div>
    </div>
    <script type="application/json" id="{gid}_cfg">{cfg}</script>
  </div>
</section>"""
        js = f"""
(function initGalleryLightbox() {{
  const cfgEl = document.getElementById("{gid}_cfg");
  if (!cfgEl) return;
  const CFG = JSON.parse(cfgEl.textContent || "{{}}");
  const items = CFG.items || [];
  const catsEl = document.getElementById("{gid}_cats");
  const grid = document.getElementById("{gid}_grid");
  const lb = document.getElementById("{gid}_lb");
  const esc = (s) => String(s || "").replace(/[&<>"']/g, (c) => ({{ "&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;","'":"&#39;" }}[c]));
  const cats = ["Todos", ...Array.from(new Set(items.map((x) => x.category || "Geral")))];
  let curCat = "Todos";

  function render() {{
    catsEl.innerHTML = cats.map((c) => `<button type="button" class="cat-pill ${{c === curCat ? "active" : ""}}" data-gcat="${{esc(c)}}">${{esc(c)}}</button>`).join("");
    const list = items.filter((x) => curCat === "Todos" || (x.category || "Geral") === curCat);
    grid.innerHTML = list.map((it) => {{
      const idx = items.indexOf(it);
      const vis = it.image ? `<img src="${{esc(it.image)}}" alt="${{esc(it.title)}}" />` : `<span style="font-size:44px;">${{esc(it.emoji || "✨")}}</span>`;
      return `<article class="s-card glb-card" data-gidx="${{idx}}"><div class="glb-thumb">${{vis}}</div><span class="tag-pill">${{esc(it.category || "Projeto")}}</span><h4>${{esc(it.title)}}</h4><p>${{esc(it.desc || "")}}</p></article>`;
    }}).join("");
  }}

  catsEl.addEventListener("click", (e) => {{
    const b = e.target.closest("[data-gcat]");
    if (!b) return;
    curCat = b.dataset.gcat;
    render();
  }});
  grid.addEventListener("click", (e) => {{
    const c = e.target.closest("[data-gidx]");
    if (!c) return;
    const it = items[Number(c.dataset.gidx)];
    if (!it) return;
    document.getElementById("{gid}_vis").innerHTML = it.image ? `<img src="${{esc(it.image)}}" alt="${{esc(it.title)}}" />` : esc(it.emoji || "✨");
    document.getElementById("{gid}_t").textContent = it.title || "";
    document.getElementById("{gid}_d").textContent = it.desc || "";
    const msg = encodeURIComponent(`Olá *${{CFG.brand}}*! Vi "${{it.title}}" na galeria e quero um igual!`);
    document.getElementById("{gid}_wa").href = CFG.wa ? `https://wa.me/${{CFG.wa}}?text=${{msg}}` : `https://wa.me/?text=${{msg}}`;
    lb.classList.add("open");
    lb.setAttribute("aria-hidden", "false");
  }});
  const closeLb = () => {{ lb.classList.remove("open"); lb.setAttribute("aria-hidden", "true"); }};
  document.getElementById("{gid}_close").addEventListener("click", closeLb);
  lb.addEventListener("click", (e) => {{ if (e.target === lb) closeLb(); }});
  render();
}})();
"""

    elif block_id == "blog_articles":
        posts = data.get("posts") if isinstance(data.get("posts"), list) and data.get("posts") else [
            {"title": "Como escolher o melhor serviço sem errar", "category": "Guia", "read_time": "3 min", "summary": "Veja os 3 critérios práticos que economizam tempo e dinheiro.", "body": "Antes de contratar, avalie portfólio real, prazo claro e atendimento direto. Um processo transparente evita surpresas e garante um resultado muito acima da média."},
            {"title": "Tendências que mais geram resultado este ano", "category": "Novidades", "read_time": "4 min", "summary": "O que os líderes do mercado estão aplicando agora.", "body": "Experiência rápida no celular, provas reais de clientes e contato em 1 clique pelo WhatsApp multiplicam a taxa de conversão e fidelização."},
            {"title": "Perguntas essenciais antes de começar", "category": "Dicas", "read_time": "2 min", "summary": "Checklist rápido para tirar sua ideia do papel hoje.", "body": "Defina seu objetivo principal, reúna fotos reais e tenha um canal ágil para responder clientes. O resto nossa equipe cuida de ponta a ponta."},
        ]
        bid = f"blog_{section_index}"
        cfg = json.dumps(posts, ensure_ascii=False).replace("</", "<\\/")
        b_html = f"""
<section class="section" id="blog">
  <div class="container">
    <div class="section-head" data-reveal>
      <span class="eyebrow">{eyebrow or "Artigos & Dicas"}</span>
      <h2 class="section-title">{title or "Conteúdos & Novidades"}</h2>
      <p class="section-sub">{subtitle or "Clique em qualquer artigo para ler na íntegra."}</p>
    </div>
    <div class="grid-auto cols-3" id="{bid}_grid"></div>
    <div class="studio-modal-backdrop" id="{bid}_mod" aria-hidden="true">
      <div class="studio-modal" role="dialog" aria-modal="true">
        <div class="blog-prog-bar"><div class="blog-prog-fill" id="{bid}_prog"></div></div>
        <button type="button" class="modal-close-x" id="{bid}_close">✕</button>
        <div class="modal-scroll-body" id="{bid}_scroll">
          <span class="tag-pill" id="{bid}_cat"></span>
          <h3 id="{bid}_t" style="margin:8px 0;"></h3>
          <p id="{bid}_body" style="line-height:1.7;color:var(--text);white-space:pre-line;"></p>
        </div>
      </div>
    </div>
    <script type="application/json" id="{bid}_cfg">{cfg}</script>
  </div>
</section>"""
        js = f"""
(function initBlog() {{
  const cfgEl = document.getElementById("{bid}_cfg");
  if (!cfgEl) return;
  const posts = JSON.parse(cfgEl.textContent || "[]");
  const grid = document.getElementById("{bid}_grid");
  const mod = document.getElementById("{bid}_mod");
  const sc = document.getElementById("{bid}_scroll");
  const prog = document.getElementById("{bid}_prog");
  const esc = (s) => String(s || "").replace(/[&<>"']/g, (c) => ({{ "&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;","'":"&#39;" }}[c]));
  grid.innerHTML = posts.map((p, i) => `
    <article class="s-card blog-card" data-bidx="${{i}}">
      <div class="cfc-top"><span class="tag-pill">${{esc(p.category || "Artigo")}}</span><small style="color:var(--muted);">⏱ ${{esc(p.read_time || "3 min")}}</small></div>
      <h3>${{esc(p.title)}}</h3>
      <p style="color:var(--muted);font-size:13.5px;">${{esc(p.summary || "")}}</p>
      <span class="srv-link">Ler artigo →</span>
    </article>`).join("");
  grid.addEventListener("click", (e) => {{
    const card = e.target.closest("[data-bidx]");
    if (!card) return;
    const p = posts[Number(card.dataset.bidx)];
    document.getElementById("{bid}_cat").textContent = `${{p.category || "Artigo"}} • ${{p.read_time || "3 min"}}`;
    document.getElementById("{bid}_t").textContent = p.title || "";
    document.getElementById("{bid}_body").textContent = p.body || p.summary || "";
    prog.style.width = "10%";
    sc.scrollTop = 0;
    mod.classList.add("open");
    mod.setAttribute("aria-hidden", "false");
  }});
  sc.addEventListener("scroll", () => {{
    const max = Math.max(1, sc.scrollHeight - sc.clientHeight);
    prog.style.width = Math.min(100, Math.round((sc.scrollTop / max) * 100)) + "%";
  }});
  const closeMod = () => {{ mod.classList.remove("open"); mod.setAttribute("aria-hidden", "true"); }};
  document.getElementById("{bid}_close").addEventListener("click", closeMod);
  mod.addEventListener("click", (e) => {{ if (e.target === mod) closeMod(); }});
}})();
"""

    elif block_id == "timeline_story":
        milestones = data.get("milestones") if isinstance(data.get("milestones"), list) and data.get("milestones") else [
            {"year": "Passo 1", "title": "Início da Jornada", "desc": "Nascemos com a missão de unir qualidade impecável e atendimento humano."},
            {"year": "Passo 2", "title": "Crescimento & Reconhecimento", "desc": "Centenas de clientes atendidos e avaliação 4.9 estrelas na região."},
            {"year": "Hoje", "title": "Experiência Digital Completa", "desc": "Agilidade no celular, transparência e excelência em cada entrega."},
        ]
        rows = "".join(
            f'<div class="tl-item" data-reveal style="--delay:{i*70}ms">'
            f'<div class="tl-dot"></div><div class="s-card tl-card">'
            f'<span class="tag-pill">{html.escape(str(m.get("year", f"Marco {i+1}")))}</span>'
            f'<h3>{html.escape(str(m.get("title", "")))}</h3>'
            f'<p>{html.escape(str(m.get("desc", "")))}</p></div></div>'
            for i, m in enumerate(milestones) if isinstance(m, dict)
        )
        b_html = f"""
<section class="section" id="historia">
  <div class="container">
    <div class="section-head" data-reveal>
      <span class="eyebrow">{eyebrow or "Nossa Trajetória"}</span>
      <h2 class="section-title">{title or "Linha do Tempo"}</h2>
    </div>
    <div class="tl-wrap">{rows}</div>
  </div>
</section>"""

    elif block_id == "booking_pro":
        pros = data.get("professionals") if isinstance(data.get("professionals"), list) and data.get("professionals") else [
            {"name": "Especialista Principal", "role": "Atendimento VIP", "emoji": "⭐"},
            {"name": "Equipe Express", "role": "Horário mais rápido", "emoji": "⚡"},
        ]
        services = data.get("services") if isinstance(data.get("services"), list) and data.get("services") else [
            "Atendimento Completo", "Avaliação / Consulta", "Combo Premium",
        ]
        slots = data.get("slots") if isinstance(data.get("slots"), list) and data.get("slots") else ["09:00", "10:30", "14:00", "16:00", "18:00", "19:30"]
        bid = f"bkp_{section_index}"
        cfg = json.dumps({"wa": wa, "brand": brand}, ensure_ascii=False).replace("</", "<\\/")
        pros_html = "".join(
            f'<button type="button" class="byo-opt{" active" if i==0 else ""}" data-pro="{html.escape(str(p.get("name","Equipe")))}">'
            f'<span>{html.escape(str(p.get("emoji","👤")))} {html.escape(str(p.get("name","Equipe")))}</span>'
            f'<small>{html.escape(str(p.get("role","Profissional")))}</small></button>'
            for i, p in enumerate(pros) if isinstance(p, dict)
        )
        srv_opts = "".join(f'<option value="{html.escape(str(s))}">{html.escape(str(s))}</option>' for s in services)
        slot_btns = "".join(f'<button type="button" class="slot-pill{" active" if i==0 else ""}" data-pslot="{html.escape(str(s))}">{html.escape(str(s))}</button>' for i, s in enumerate(slots))
        b_html = f"""
<section class="section" id="agendamento-pro">
  <div class="container">
    <div class="section-head" data-reveal>
      <span class="eyebrow">{eyebrow or "Agenda Online"}</span>
      <h2 class="section-title">{title or "Escolha Profissional, Data e Horário"}</h2>
      <p class="section-sub">{subtitle or "Reserve em poucos segundos e salve direto na sua agenda."}</p>
    </div>
    <form class="s-card booking-card" id="{bid}_form" data-reveal>
      <div class="bf-field"><label>1. Profissional</label><div class="byo-grid" id="{bid}_pros">{pros_html}</div></div>
      <div class="booking-grid">
        <div class="bf-field"><label>2. Seu nome</label><input type="text" id="{bid}_name" placeholder="Como podemos te chamar?" required /></div>
        <div class="bf-field"><label>3. Serviço</label><select id="{bid}_srv">{srv_opts}</select></div>
        <div class="bf-field"><label>4. Data</label><input type="date" id="{bid}_date" required /></div>
      </div>
      <div class="bf-field"><label>5. Horário disponível</label><div class="slot-pills" id="{bid}_slots">{slot_btns}</div></div>
      <div class="hero-actions">
        <button type="submit" class="btn btn-primary">📲 Confirmar no WhatsApp</button>
        <a class="btn btn-outline btn-sm" id="{bid}_gcal" href="#" target="_blank" rel="noopener">📅 Salvar no Google Agenda</a>
      </div>
    </form>
    <script type="application/json" id="{bid}_cfg">{cfg}</script>
  </div>
</section>"""
        js = f"""
(function initBookingPro() {{
  const form = document.getElementById("{bid}_form");
  const cfgEl = document.getElementById("{bid}_cfg");
  if (!form || !cfgEl) return;
  const CFG = JSON.parse(cfgEl.textContent || "{{}}");
  const dateEl = document.getElementById("{bid}_date");
  const gcal = document.getElementById("{bid}_gcal");
  let selPro = (form.querySelector("[data-pro].active") || {{}}).dataset?.pro || "Equipe";
  let selSlot = (form.querySelector("[data-pslot].active") || {{}}).dataset?.pslot || "09:00";
  if (dateEl && !dateEl.value) dateEl.value = new Date().toISOString().slice(0, 10);

  function syncGcal() {{
    const d = (dateEl.value || "").replace(/-/g, "");
    const hm = selSlot.replace(":", "") + "00";
    const srv = document.getElementById("{bid}_srv").value;
    const text = encodeURIComponent(`${{CFG.brand}} - ${{srv}} (${{selPro}})`);
    gcal.href = `https://calendar.google.com/calendar/render?action=TEMPLATE&text=${{text}}&dates=${{d}}T${{hm}}/${{d}}T${{hm}}`;
  }}
  syncGcal();

  document.getElementById("{bid}_pros").addEventListener("click", (e) => {{
    const b = e.target.closest("[data-pro]");
    if (!b) return;
    selPro = b.dataset.pro;
    form.querySelectorAll("[data-pro]").forEach((x) => x.classList.toggle("active", x === b));
    syncGcal();
  }});
  document.getElementById("{bid}_slots").addEventListener("click", (e) => {{
    const b = e.target.closest("[data-pslot]");
    if (!b) return;
    selSlot = b.dataset.pslot;
    form.querySelectorAll("[data-pslot]").forEach((x) => x.classList.toggle("active", x === b));
    syncGcal();
  }});
  dateEl.addEventListener("change", syncGcal);
  document.getElementById("{bid}_srv").addEventListener("change", syncGcal);

  form.addEventListener("submit", (e) => {{
    e.preventDefault();
    const nm = document.getElementById("{bid}_name").value.trim();
    const srv = document.getElementById("{bid}_srv").value;
    const msg = encodeURIComponent(`Olá *${{CFG.brand}}*! Quero agendar:\\n• Cliente: ${{nm}}\\n• Profissional: ${{selPro}}\\n• Serviço: ${{srv}}\\n• Data: ${{dateEl.value}} às ${{selSlot}}`);
    if (window.studioSound) window.studioSound("success");
    window.open(CFG.wa ? `https://wa.me/${{CFG.wa}}?text=${{msg}}` : `https://wa.me/?text=${{msg}}`, "_blank");
  }});
}})();
"""

    elif block_id == "event_gifts_pix":
        gifts = data.get("gifts") if isinstance(data.get("gifts"), list) and data.get("gifts") else [
            {"name": "Jantar Especial", "price": 120.0, "emoji": "🍷"},
            {"name": "Cota Lua de Mel / Viagem", "price": 250.0, "emoji": "✈️"},
            {"name": "Kit Café da Manhã", "price": 85.0, "emoji": "☕"},
            {"name": "Mimo Livre com Carinho", "price": 50.0, "emoji": "🎁"},
        ]
        eid = f"gift_{section_index}"
        cfg = json.dumps({"gifts": gifts, "pixKey": pix_key or wa or "chave@pix.com", "brand": brand, "wa": wa}, ensure_ascii=False).replace("</", "<\\/")
        cards = "".join(
            f'<article class="s-card gift-card" data-reveal style="--delay:{i*60}ms">'
            f'<span class="gift-emo">{html.escape(str(g.get("emoji","🎁")))}</span>'
            f'<h3>{html.escape(str(g.get("name","Presente")))}</h3>'
            f'<strong class="cfc-price">R$ {float(g.get("price", 50)):.2f}'.replace(".", ",") + '</strong>'
            f'<button type="button" class="btn btn-primary btn-sm full-w" data-gift-idx="{i}">⚡ Presentear via Pix</button></article>'
            for i, g in enumerate(gifts) if isinstance(g, dict)
        )
        b_html = f"""
<section class="section" id="presentes">
  <div class="container">
    <div class="section-head" data-reveal>
      <span class="eyebrow">🎁 Lista de Presentes</span>
      <h2 class="section-title">{title or "Presenteie com Praticidade via Pix"}</h2>
      <p class="section-sub">{subtitle or "Escolha um mimo abaixo para copiar o Pix Copia-e-Cola na hora."}</p>
    </div>
    <div class="grid-auto cols-4">{cards}</div>
    <div class="s-card pix-checkout-box" id="{eid}_box" hidden style="max-width:420px;margin:18px auto 0;">
      <strong id="{eid}_gname"></strong>
      <img id="{eid}_qr" class="pix-qr-img" alt="QR Pix Presente" />
      <code id="{eid}_code" class="pix-code-txt"></code>
      <button type="button" class="btn btn-primary btn-sm full-w" id="{eid}_copy">📋 Copiar Código Pix</button>
    </div>
    <script type="application/json" id="{eid}_cfg">{cfg}</script>
  </div>
</section>"""
        js = f"""
(function initEventGifts() {{
  const cfgEl = document.getElementById("{eid}_cfg");
  const box = document.getElementById("{eid}_box");
  if (!cfgEl || !box) return;
  const CFG = JSON.parse(cfgEl.textContent || "{{}}");
  function buildPix(key, name, amount) {{
    const tlv = (id, val) => id + String(val.length).padStart(2, "0") + val;
    const cn = String(name || "EVENTO").normalize("NFD").replace(/[\\u0300-\\u036f]/g, "").replace(/[^A-Za-z0-9 ]/g, "").slice(0, 25).toUpperCase() || "EVENTO";
    let p = tlv("00", "01") + tlv("26", tlv("00", "br.gov.bcb.pix") + tlv("01", String(key).trim())) + tlv("52", "0000") + tlv("53", "986") + tlv("54", Number(amount).toFixed(2)) + tlv("58", "BR") + tlv("59", cn) + tlv("60", "BRASIL") + tlv("62", tlv("05", "PRESENTE")) + "6304";
    let crc = 0xFFFF;
    for (let i = 0; i < p.length; i++) {{ crc ^= p.charCodeAt(i) << 8; for (let j = 0; j < 8; j++) crc = (crc & 0x8000) ? ((crc << 1) ^ 0x1021) : (crc << 1); }}
    return p + (crc & 0xFFFF).toString(16).toUpperCase().padStart(4, "0");
  }}
  document.addEventListener("click", (e) => {{
    const b = e.target.closest("[data-gift-idx]");
    if (!b) return;
    const g = CFG.gifts[Number(b.dataset.giftIdx)];
    if (!g) return;
    const code = buildPix(CFG.pixKey, CFG.brand, g.price || 50);
    document.getElementById("{eid}_gname").textContent = `🎁 ${{g.name}} — R$ ${{Number(g.price || 50).toFixed(2).replace(".", ",")}}`;
    document.getElementById("{eid}_code").textContent = code;
    document.getElementById("{eid}_qr").src = `https://api.qrserver.com/v1/create-qr-code/?size=220x220&margin=8&data=${{encodeURIComponent(code)}}`;
    box.hidden = false;
    box.scrollIntoView({{ behavior: "smooth", block: "nearest" }});
  }});
  document.getElementById("{eid}_copy").addEventListener("click", async () => {{
    try {{ await navigator.clipboard.writeText(document.getElementById("{eid}_code").textContent); }} catch (e) {{}}
    if (window.studioToast) window.studioToast("⚡ Pix do presente copiado!");
  }});
}})();
"""

    elif block_id == "biolink_media":
        pix_btn = (
            f'<button type="button" class="btn btn-outline full-w" id="bioQuickPix" data-pix="{html.escape(pix_key)}">⚡ Copiar Chave Pix: {html.escape(pix_key)}</button>'
            if pix_key else ""
        )
        b_html = f"""
<section class="section compact-sec">
  <div class="container" style="max-width:520px;display:flex;flex-direction:column;gap:12px;">
    {pix_btn}
    <form class="s-card" id="bioMiniContact" style="display:flex;flex-direction:column;gap:10px;">
      <strong style="font-size:15px;">💬 Mande uma mensagem rápida</strong>
      <input type="text" id="bioMsgTxt" placeholder="Escreva sua dúvida ou pedido..." required style="padding:11px;border-radius:11px;border:1px solid var(--border-strong);background:var(--bg);color:var(--text);" />
      <button type="submit" class="btn btn-primary full-w">Enviar no WhatsApp →</button>
    </form>
  </div>
</section>"""
        wa_js = json.dumps(wa).replace("</", "<\\/")
        js = f"""
(function initBioMedia() {{
  const pb = document.getElementById("bioQuickPix");
  if (pb) pb.addEventListener("click", async () => {{
    try {{ await navigator.clipboard.writeText(pb.dataset.pix || ""); }} catch (e) {{}}
    if (window.studioToast) window.studioToast("⚡ Chave Pix copiada!");
  }});
  const f = document.getElementById("bioMiniContact");
  if (f) f.addEventListener("submit", (e) => {{
    e.preventDefault();
    const txt = encodeURIComponent(document.getElementById("bioMsgTxt").value.trim());
    const wa = {wa_js};
    window.open(wa ? `https://wa.me/${{wa}}?text=${{txt}}` : `https://wa.me/?text=${{txt}}`, "_blank");
  }});
}})();
"""
    else:
        return "", "", ""

    css = """
/* === Conteúdo, Galeria Pro, Blog, Timeline & Presentes === */
.vid-frame { padding: 8px; margin-bottom: 18px; }
.vid-frame iframe { width: 100%; aspect-ratio: 16 / 9; border: none; border-radius: 14px; display: block; }
.glb-card { cursor: pointer; display: flex; flex-direction: column; gap: 8px; }
.glb-thumb { height: 150px; border-radius: 12px; background: var(--surface-2); display: grid; place-items: center; overflow: hidden; }
.glb-thumb img { width: 100%; height: 100%; object-fit: cover; }
.glb-card p { font-size: 13px; color: var(--muted); }

.blog-card { cursor: pointer; display: flex; flex-direction: column; gap: 10px; }
.blog-prog-bar { height: 4px; width: 100%; background: var(--surface-2); }
.blog-prog-fill { height: 100%; width: 10%; background: var(--primary); transition: width 0.15s ease; }

.tl-wrap { position: relative; max-width: 720px; margin: 0 auto; padding-left: 24px; border-left: 2px solid rgba(var(--primary-rgb), 0.35); display: flex; flex-direction: column; gap: 16px; }
.tl-item { position: relative; }
.tl-dot { position: absolute; left: -31px; top: 20px; width: 12px; height: 12px; border-radius: 50%; background: var(--primary); box-shadow: 0 0 12px var(--primary); }
.tl-card { display: flex; flex-direction: column; gap: 6px; }
.tl-card p { font-size: 13.5px; color: var(--muted); }

.gift-card { text-align: center; align-items: center; display: flex; flex-direction: column; gap: 10px; }
.gift-emo { font-size: 38px; }
"""
    return b_html, css, js
