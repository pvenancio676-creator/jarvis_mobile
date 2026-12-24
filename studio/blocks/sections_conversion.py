#!/usr/bin/env python3
"""
J.A.R.V.I.S. Super Studio Neural - Blocos de Conversão, Funis & Gamificação (Fase 5 - Bloco 4)
- interactive_quiz: Quiz / Diagnóstico Interativo com barra de progresso e envio no WhatsApp
- live_calculator: Simulador / Calculadora ao Vivo (m², parcelas, convidados ou estimativa)
- discount_wheel: Roleta de Descontos interativa em Canvas 2D com cupom copiável
- social_proof_toast: Notificação discreta de prova social no canto da tela
"""

import html
import json
from typing import Any, Dict, Tuple


def render_conversion_block(
    block_id: str,
    data: Dict[str, Any],
    blueprint: Dict[str, Any],
    theme: Dict[str, Any],
    section_index: int = 0,
) -> Tuple[str, str, str]:
    eyebrow = html.escape(str(data.get("eyebrow") or "Interativo"))
    title = html.escape(str(data.get("title") or ""))
    subtitle = html.escape(str(data.get("subtitle") or ""))
    wa = str(blueprint.get("whatsapp") or "")
    brand = str(blueprint.get("name") or "Marca")
    js = ""

    if block_id == "interactive_quiz":
        questions = data.get("questions") if isinstance(data.get("questions"), list) and data.get("questions") else [
            {"q": "Qual é o seu principal objetivo hoje?", "options": ["Resultado rápido", "Melhor custo-benefício", "Atendimento VIP personalizado"]},
            {"q": "Quando você pretende começar?", "options": ["Ainda hoje", "Esta semana", "Estou pesquisando opções"]},
            {"q": "Como prefere receber nossa recomendação?", "options": ["Mensagem no WhatsApp", "Orçamento detalhado", "Agendar avaliação"]},
        ]
        qid = f"quiz_{section_index}"
        cfg = json.dumps({"questions": questions, "wa": wa, "brand": brand, "result_title": data.get("result_title") or "Plano Ideal Encontrado!"}, ensure_ascii=False).replace("</", "<\\/")
        b_html = f"""
<section class="section" id="quiz">
  <div class="container">
    <div class="section-head" data-reveal>
      <span class="eyebrow">{eyebrow or "Diagnóstico Rápido"}</span>
      <h2 class="section-title">{title or "Descubra a Opção Ideal para Você"}</h2>
      <p class="section-sub">{subtitle or "Responda 3 perguntas rápidas e receba uma recomendação sob medida."}</p>
    </div>
    <div class="s-card quiz-box" id="{qid}" data-reveal>
      <div class="quiz-bar"><div class="quiz-fill" id="{qid}_fill"></div></div>
      <div id="{qid}_stage"></div>
    </div>
    <script type="application/json" id="{qid}_cfg">{cfg}</script>
  </div>
</section>"""
        js = f"""
(function initQuiz() {{
  const cfgEl = document.getElementById("{qid}_cfg");
  const stage = document.getElementById("{qid}_stage");
  const fill = document.getElementById("{qid}_fill");
  if (!cfgEl || !stage) return;
  const CFG = JSON.parse(cfgEl.textContent || "{{}}");
  const qs = CFG.questions || [];
  const esc = (s) => String(s || "").replace(/[&<>"']/g, (c) => ({{ "&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;","'":"&#39;" }}[c]));
  let step = 0;
  const answers = [];

  function render() {{
    const pct = Math.round((step / Math.max(1, qs.length)) * 100);
    fill.style.width = pct + "%";
    if (step >= qs.length) {{
      fill.style.width = "100%";
      const summary = answers.map((a, i) => `<li><strong>${{i + 1}}.</strong> ${{esc(a.q)}}: <em>${{esc(a.a)}}</em></li>`).join("");
      const waText = encodeURIComponent(
        `Olá *${{CFG.brand}}*! Fiz o diagnóstico no site:\\n` +
        answers.map((a, i) => `${{i + 1}}. ${{a.q}} → ${{a.a}}`).join("\\n")
      );
      const waHref = CFG.wa ? `https://wa.me/${{CFG.wa}}?text=${{waText}}` : `https://wa.me/?text=${{waText}}`;
      stage.innerHTML = `
        <div class="quiz-res">
          <span class="tag-pill green">✓ Análise Concluída</span>
          <h3>${{esc(CFG.result_title)}}</h3>
          <ul class="quiz-sum">${{summary}}</ul>
          <div class="hero-actions" style="margin-top:14px;">
            <a class="btn btn-primary" href="${{waHref}}" target="_blank" rel="noopener">📲 Receber Recomendação no WhatsApp</a>
            <button type="button" class="btn btn-outline btn-sm" id="{qid}_retry">Refazer</button>
          </div>
        </div>`;
      const retry = document.getElementById("{qid}_retry");
      if (retry) retry.addEventListener("click", () => {{ step = 0; answers.length = 0; render(); }});
      return;
    }}
    const cur = qs[step];
    stage.innerHTML = `
      <span class="quiz-step-lbl">Pergunta ${{step + 1}} de ${{qs.length}}</span>
      <h3 class="quiz-q">${{esc(cur.q)}}</h3>
      <div class="quiz-opts">${{(cur.options || []).map((o, idx) => `<button type="button" class="quiz-opt-btn" data-qopt="${{idx}}">${{esc(o)}} →</button>`).join("")}}</div>`;
  }}

  stage.addEventListener("click", (e) => {{
    const b = e.target.closest("[data-qopt]");
    if (!b) return;
    const cur = qs[step];
    answers.push({{ q: cur.q, a: cur.options[Number(b.dataset.qopt)] }});
    step += 1;
    if (window.studioSound) window.studioSound("tap");
    render();
  }});
  render();
}})();
"""

    elif block_id == "live_calculator":
        mode = str(data.get("calc_mode") or "area").lower()  # area | installments | guests
        unit_label = html.escape(str(data.get("unit_label") or ("Metros quadrados (m²)" if mode == "area" else ("Número de convidados" if mode == "guests" else "Valor do bem (R$)"))))
        unit_price = float(data.get("unit_price") or (180.0 if mode == "area" else (65.0 if mode == "guests" else 50000.0)))
        min_v = float(data.get("min_val") or (10 if mode == "area" else (20 if mode == "guests" else 10000)))
        max_v = float(data.get("max_val") or (300 if mode == "area" else (300 if mode == "guests" else 500000)))
        cid = f"calc_{section_index}"
        cfg = json.dumps({"mode": mode, "unitPrice": unit_price, "unitLabel": unit_label, "wa": wa, "brand": brand}, ensure_ascii=False).replace("</", "<\\/")
        b_html = f"""
<section class="section" id="simulador">
  <div class="container">
    <div class="section-head" data-reveal>
      <span class="eyebrow">{eyebrow or "Simulador Online"}</span>
      <h2 class="section-title">{title or "Simule seu Orçamento em Tempo Real"}</h2>
      <p class="section-sub">{subtitle or "Ajuste os controles abaixo para ver uma estimativa instantânea."}</p>
    </div>
    <div class="s-card calc-grid" id="{cid}" data-reveal>
      <div class="calc-inputs">
        <label class="calc-lbl">{unit_label}: <strong id="{cid}_v1">0</strong></label>
        <input type="range" id="{cid}_r1" min="{int(min_v)}" max="{int(max_v)}" value="{int((min_v + max_v) / 3)}" />
        <label class="calc-lbl" style="margin-top:12px;">{"Nível de acabamento / pacote" if mode != "installments" else "Prazo (meses)"}: <strong id="{cid}_v2">Padrão</strong></label>
        <select id="{cid}_s2" class="calc-sel">
          {('<option value="12">12x</option><option value="24" selected>24x</option><option value="36">36x</option><option value="48">48x</option><option value="60">60x</option>' if mode == "installments" else '<option value="1">Essencial (1.0x)</option><option value="1.25" selected>Premium (1.25x)</option><option value="1.55">Alto Padrão (1.55x)</option>')}
        </select>
      </div>
      <div class="calc-result">
        <span>Estimativa calculada</span>
        <strong class="calc-big" id="{cid}_out">R$ 0,00</strong>
        <small id="{cid}_note">Valores estimados — confirme condições especiais no WhatsApp.</small>
        <button type="button" class="btn btn-primary full-w" id="{cid}_send" style="margin-top:10px;">📲 Enviar Simulação no WhatsApp</button>
      </div>
    </div>
    <script type="application/json" id="{cid}_cfg">{cfg}</script>
  </div>
</section>"""
        js = f"""
(function initLiveCalc() {{
  const cfgEl = document.getElementById("{cid}_cfg");
  if (!cfgEl) return;
  const CFG = JSON.parse(cfgEl.textContent || "{{}}");
  const r1 = document.getElementById("{cid}_r1");
  const s2 = document.getElementById("{cid}_s2");
  const v1 = document.getElementById("{cid}_v1");
  const v2 = document.getElementById("{cid}_v2");
  const out = document.getElementById("{cid}_out");
  const send = document.getElementById("{cid}_send");
  const fmt = (v) => "R$ " + Number(v || 0).toLocaleString("pt-BR", {{ minimumFractionDigits: 2, maximumFractionDigits: 2 }});

  let lastSummary = "";
  function update() {{
    const q = Number(r1.value || 0);
    const mult = Number(s2.value || 1);
    if (CFG.mode === "installments") {{
      v1.textContent = fmt(q);
      v2.textContent = mult + " meses";
      const rate = 0.014;
      const pmt = (q * rate) / (1 - Math.pow(1 + rate, -mult));
      out.textContent = `${{mult}}x de ${{fmt(pmt)}}`;
      lastSummary = `Valor: ${{fmt(q)}} em ${{mult}}x de ${{fmt(pmt)}}`;
    }} else {{
      v1.textContent = String(q);
      v2.textContent = s2.options[s2.selectedIndex].text;
      const total = q * Number(CFG.unitPrice || 100) * mult;
      out.textContent = fmt(total);
      lastSummary = `${{CFG.unitLabel}}: ${{q}} | Pacote: ${{v2.textContent}} | Estimativa: ${{fmt(total)}}`;
    }}
  }}
  r1.addEventListener("input", update);
  s2.addEventListener("change", update);
  send.addEventListener("click", () => {{
    const msg = encodeURIComponent(`Olá *${{CFG.brand}}*! Fiz uma simulação no site:\\n• ${{lastSummary}}`);
    window.open(CFG.wa ? `https://wa.me/${{CFG.wa}}?text=${{msg}}` : `https://wa.me/?text=${{msg}}`, "_blank");
  }});
  update();
}})();
"""

    elif block_id == "discount_wheel":
        prizes = data.get("prizes") if isinstance(data.get("prizes"), list) and len(data.get("prizes")) >= 4 else [
            {"label": "10% OFF", "code": "ROLETA10"},
            {"label": "Frete Grátis", "code": "FRETEGRATIS"},
            {"label": "5% OFF", "code": "VIP5"},
            {"label": "Brinde Extra", "code": "BRINDE"},
            {"label": "15% OFF", "code": "SUPER15"},
            {"label": "Cupom R$10", "code": "GANHE10"},
        ]
        wid = f"wheel_{section_index}"
        cfg = json.dumps({"prizes": prizes, "wa": wa, "brand": brand}, ensure_ascii=False).replace("</", "<\\/")
        b_html = f"""
<section class="section" id="roleta">
  <div class="container">
    <div class="section-head" data-reveal>
      <span class="eyebrow">🎁 Sorteio Instantâneo</span>
      <h2 class="section-title">{title or "Gire a Roleta e Ganhe um Cupom!"}</h2>
      <p class="section-sub">{subtitle or "Toque no botão para tentar a sorte e destravar seu desconto exclusivo."}</p>
    </div>
    <div class="s-card wheel-wrap" data-reveal="zoom">
      <div class="wheel-stage">
        <div class="wheel-pointer">▼</div>
        <canvas id="{wid}_canvas" width="280" height="280"></canvas>
      </div>
      <div class="wheel-side">
        <button type="button" class="btn btn-primary full-w" id="{wid}_spin">🎡 Girar Roleta Agora</button>
        <div id="{wid}_res" class="wheel-result" hidden></div>
      </div>
    </div>
    <script type="application/json" id="{wid}_cfg">{cfg}</script>
  </div>
</section>"""
        js = f"""
(function initDiscountWheel() {{
  const cfgEl = document.getElementById("{wid}_cfg");
  const cv = document.getElementById("{wid}_canvas");
  const spinBtn = document.getElementById("{wid}_spin");
  const resEl = document.getElementById("{wid}_res");
  if (!cfgEl || !cv) return;
  const CFG = JSON.parse(cfgEl.textContent || "{{}}");
  const prizes = CFG.prizes || [];
  const ctx = cv.getContext("2d");
  const colors = ["#dc2626", "#f59e0b", "#2563eb", "#10b981", "#7c3aed", "#ec4899"];
  const esc = (s) => String(s || "").replace(/[&<>"']/g, (c) => ({{ "&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;","'":"&#39;" }}[c]));
  let angle = 0, spinning = false;

  function draw() {{
    const cx = 140, cy = 140, r = 132;
    const slice = (Math.PI * 2) / prizes.length;
    ctx.clearRect(0, 0, 280, 280);
    prizes.forEach((p, i) => {{
      const a0 = angle + i * slice;
      ctx.beginPath();
      ctx.moveTo(cx, cy);
      ctx.arc(cx, cy, r, a0, a0 + slice);
      ctx.closePath();
      ctx.fillStyle = colors[i % colors.length];
      ctx.fill();
      ctx.strokeStyle = "rgba(255,255,255,0.35)";
      ctx.lineWidth = 2;
      ctx.stroke();
      ctx.save();
      ctx.translate(cx, cy);
      ctx.rotate(a0 + slice / 2);
      ctx.fillStyle = "#fff";
      ctx.font = "bold 13px sans-serif";
      ctx.textAlign = "right";
      ctx.fillText(String(p.label || "").slice(0, 14), r - 14, 5);
      ctx.restore();
    }});
    ctx.beginPath();
    ctx.arc(cx, cy, 22, 0, Math.PI * 2);
    ctx.fillStyle = "#0f172a";
    ctx.fill();
    ctx.strokeStyle = "#fff";
    ctx.lineWidth = 3;
    ctx.stroke();
  }}

  spinBtn.addEventListener("click", () => {{
    if (spinning) return;
    spinning = true;
    spinBtn.disabled = true;
    const winIdx = Math.floor(Math.random() * prizes.length);
    const slice = (Math.PI * 2) / prizes.length;
    const target = -Math.PI / 2 - (winIdx + 0.5) * slice + Math.PI * 10;
    const startA = angle;
    const startT = performance.now();
    const dur = 3400;
    function anim(now) {{
      const t = Math.min(1, (now - startT) / dur);
      const ease = 1 - Math.pow(1 - t, 3);
      angle = startA + (target - startA) * ease;
      draw();
      if (t < 1) requestAnimationFrame(anim);
      else {{
        spinning = false;
        const win = prizes[winIdx];
        const msg = encodeURIComponent(`Olá *${{CFG.brand}}*! Ganhei *${{win.label}}* na roleta (cupom ${{win.code}})!`);
        const waHref = CFG.wa ? `https://wa.me/${{CFG.wa}}?text=${{msg}}` : `https://wa.me/?text=${{msg}}`;
        resEl.hidden = false;
        resEl.innerHTML = `
          <span class="tag-pill green">🎉 Você ganhou!</span>
          <h3>${{esc(win.label)}}</h3>
          <p>Use o cupom: <code>${{esc(win.code)}}</code></p>
          <a class="btn btn-primary btn-sm full-w" href="${{waHref}}" target="_blank" rel="noopener">📲 Resgatar no WhatsApp</a>`;
        if (window.studioSound) window.studioSound("success");
      }}
    }}
    requestAnimationFrame(anim);
  }});
  draw();
}})();
"""

    elif block_id == "social_proof_toast":
        events = data.get("events") if isinstance(data.get("events"), list) and data.get("events") else [
            "Mariana acabou de fazer um pedido pelo WhatsApp",
            "Carlos garantiu o cupom PRIMEIRA10 agora há pouco",
            "14 pessoas estão vendo esta página agora",
        ]
        cfg = json.dumps(events, ensure_ascii=False).replace("</", "<\\/")
        b_html = f'<div id="studioSocialProof" class="sp-toast" aria-live="polite"></div><script type="application/json" id="studioSpData">{cfg}</script>'
        js = """
(function initSocialProof() {
  const box = document.getElementById("studioSocialProof");
  const dataEl = document.getElementById("studioSpData");
  if (!box || !dataEl) return;
  const list = JSON.parse(dataEl.textContent || "[]");
  if (!list.length) return;
  let i = 0;
  function pop() {
    if (document.hidden) return;
    box.textContent = "🔥 " + list[i % list.length];
    box.classList.add("show");
    i++;
    setTimeout(() => box.classList.remove("show"), 4200);
  }
  setTimeout(pop, 4500);
  setInterval(pop, 18000);
})();
"""
    else:
        return "", "", ""

    css = """
/* === Conversão: Quiz, Calculadora, Roleta & Prova Social === */
.quiz-box { max-width: 680px; margin: 0 auto; display: flex; flex-direction: column; gap: 16px; }
.quiz-bar { height: 7px; border-radius: 99px; background: var(--surface-2); overflow: hidden; }
.quiz-fill { height: 100%; width: 0%; background: linear-gradient(90deg, var(--primary), var(--secondary)); transition: width 0.35s ease; }
.quiz-step-lbl { font-size: 11.5px; text-transform: uppercase; letter-spacing: 1px; color: var(--primary); font-weight: 700; }
.quiz-q { font-size: 20px; margin: 6px 0 14px; }
.quiz-opts { display: flex; flex-direction: column; gap: 9px; }
.quiz-opt-btn {
  text-align: left; padding: 13px 16px; border-radius: 13px; border: 1px solid var(--border-strong);
  background: var(--surface-2); color: var(--text); font-size: 14.5px; font-weight: 600; cursor: pointer; transition: all 0.2s ease;
}
.quiz-opt-btn:hover { border-color: var(--primary); background: rgba(var(--primary-rgb), 0.14); transform: translateX(4px); }
.quiz-sum { list-style: none; display: flex; flex-direction: column; gap: 7px; margin-top: 10px; font-size: 13.5px; color: var(--muted); }

.calc-grid { display: grid; grid-template-columns: 1fr; gap: 20px; align-items: center; }
@media (min-width: 720px) { .calc-grid { grid-template-columns: 1.2fr 1fr; } }
.calc-lbl { display: block; font-size: 13.5px; margin-bottom: 6px; }
.calc-inputs input[type="range"] { width: 100%; accent-color: var(--primary); }
.calc-sel { width: 100%; padding: 11px 12px; border-radius: 12px; border: 1px solid var(--border-strong); background: var(--bg); color: var(--text); font-size: 14px; }
.calc-result { padding: 18px; border-radius: 16px; background: var(--surface-2); text-align: center; display: flex; flex-direction: column; gap: 6px; }
.calc-big { font-size: clamp(26px, 4vw, 36px); color: var(--primary); font-family: var(--font-heading); }
.calc-result small { font-size: 12px; color: var(--muted); }

.wheel-wrap { display: flex; flex-wrap: wrap; align-items: center; justify-content: center; gap: 26px; max-width: 720px; margin: 0 auto; }
.wheel-stage { position: relative; display: grid; place-items: center; }
.wheel-pointer { position: absolute; top: -8px; font-size: 24px; color: var(--primary); z-index: 3; text-shadow: 0 2px 8px rgba(0,0,0,0.6); }
.wheel-side { flex: 1; min-width: 220px; display: flex; flex-direction: column; gap: 12px; }
.wheel-result { padding: 14px; border-radius: 14px; background: var(--surface-2); text-align: center; display: flex; flex-direction: column; gap: 8px; }
.wheel-result code { padding: 4px 10px; border-radius: 8px; background: var(--bg); color: var(--primary); font-weight: 800; font-size: 14px; }

.sp-toast {
  position: fixed; left: 14px; bottom: 72px; z-index: 52; max-width: 280px;
  padding: 10px 14px; border-radius: 14px; background: var(--surface); border: 1px solid var(--border-strong);
  color: var(--text); font-size: 12.5px; font-weight: 600; box-shadow: var(--shadow);
  transform: translateY(20px); opacity: 0; pointer-events: none; transition: all 0.35s ease;
}
.sp-toast.show { transform: translateY(0); opacity: 0.96; }
"""
    return b_html, css, js
