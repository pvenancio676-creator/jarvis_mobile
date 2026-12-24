#!/usr/bin/env python3
"""
J.A.R.V.I.S. Super Studio Neural - Blocos Avançados de Comércio (Fase 5 - Bloco 3)
- build_your_own: Construtor "Monte o Seu" Passo-a-Passo (Açaí, Marmitaria, Poke, Burger, Cestas)
- catalog_filter_compare: Catálogo Avançado com Slider de Preço, Filtros por Atributo e Comparador Lado a Lado
"""

import html
import json
from typing import Any, Dict, Tuple


def render_commerce_pro_block(
    block_id: str,
    data: Dict[str, Any],
    blueprint: Dict[str, Any],
    theme: Dict[str, Any],
    section_index: int = 0,
) -> Tuple[str, str, str]:
    eyebrow = html.escape(str(data.get("eyebrow") or "Personalização Interativa"))
    title = html.escape(str(data.get("title") or ""))
    subtitle = html.escape(str(data.get("subtitle") or ""))
    wa = str(blueprint.get("whatsapp") or "")
    brand = str(blueprint.get("name") or "Loja")
    js = ""

    if block_id == "build_your_own":
        steps = data.get("steps") if isinstance(data.get("steps"), list) and data.get("steps") else [
            {
                "title": "1. Escolha o Tamanho",
                "type": "single",
                "options": [
                    {"name": "300ml", "price": 16.0},
                    {"name": "500ml (Mais Pedido)", "price": 22.0},
                    {"name": "700ml", "price": 29.0},
                ],
            },
            {
                "title": "2. Escolha a Base",
                "type": "single",
                "options": [
                    {"name": "Açaí Tradicional Puro", "price": 0.0},
                    {"name": "Açaí Zero Açúcar", "price": 2.0},
                    {"name": "Meio Açaí + Meio Cupuaçu", "price": 2.5},
                ],
            },
            {
                "title": "3. Acompanhamentos (até 4 grátis)",
                "type": "multi",
                "max": 4,
                "options": [
                    {"name": "Leite em Pó", "price": 0.0},
                    {"name": "Granola Crocante", "price": 0.0},
                    {"name": "Paçoca", "price": 0.0},
                    {"name": "Banana", "price": 0.0},
                    {"name": "Morango Fresco", "price": 3.5},
                    {"name": "Nutella Original", "price": 6.0},
                ],
            },
            {
                "title": "4. Calda Final",
                "type": "single",
                "options": [
                    {"name": "Leite Condensado", "price": 0.0},
                    {"name": "Mel Orgânico", "price": 1.5},
                    {"name": "Calda de Chocolate", "price": 1.5},
                    {"name": "Sem calda", "price": 0.0},
                ],
            },
        ]
        cfg = json.dumps({"steps": steps, "wa": wa, "brand": brand}, ensure_ascii=False).replace("</", "<\\/")
        bid = f"byo_{section_index}"
        b_html = f"""
<section class="section" id="monte-o-seu">
  <div class="container">
    <div class="section-head" data-reveal>
      <span class="eyebrow">{eyebrow}</span>
      <h2 class="section-title">{title or "Monte o Seu do Jeito que Você Ama"}</h2>
      <p class="section-sub">{subtitle or "Personalize cada etapa em segundos e envie pronto no WhatsApp."}</p>
    </div>
    <div class="s-card byo-shell" id="{bid}" data-reveal>
      <div class="byo-steps-mount" id="{bid}_steps"></div>
      <div class="byo-footer">
        <div>
          <span class="byo-lbl">Total personalizado</span>
          <strong class="byo-total" id="{bid}_total">R$ 0,00</strong>
        </div>
        <button type="button" class="btn btn-primary" id="{bid}_send">📲 Pedir no WhatsApp</button>
      </div>
    </div>
    <script type="application/json" id="{bid}_cfg">{cfg}</script>
  </div>
</section>"""
        js = f"""
(function initBuildYourOwn() {{
  const cfgEl = document.getElementById("{bid}_cfg");
  const mount = document.getElementById("{bid}_steps");
  const totalEl = document.getElementById("{bid}_total");
  const sendBtn = document.getElementById("{bid}_send");
  if (!cfgEl || !mount) return;
  const CFG = JSON.parse(cfgEl.textContent || "{{}}");
  const fmt = (v) => "R$ " + Number(v || 0).toFixed(2).replace(".", ",");
  const esc = (s) => String(s || "").replace(/[&<>"']/g, (c) => ({{ "&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;","'":"&#39;" }}[c]));
  const state = (CFG.steps || []).map((st) => st.type === "multi" ? [] : [0]);

  function calc() {{
    let sum = 0;
    (CFG.steps || []).forEach((st, si) => {{
      (state[si] || []).forEach((oi) => {{
        const opt = (st.options || [])[oi];
        if (opt) sum += Number(opt.price || 0);
      }});
    }});
    totalEl.textContent = fmt(sum);
    return sum;
  }}

  function render() {{
    mount.innerHTML = (CFG.steps || []).map((st, si) => {{
      const opts = (st.options || []).map((o, oi) => {{
        const active = (state[si] || []).includes(oi) ? " active" : "";
        const pr = Number(o.price || 0) > 0 ? `<small>+ ${{fmt(o.price)}}</small>` : `<small>Incluso</small>`;
        return `<button type="button" class="byo-opt${{active}}" data-si="${{si}}" data-oi="${{oi}}"><span>${{esc(o.name)}}</span>${{pr}}</button>`;
      }}).join("");
      return `<div class="byo-step"><h4>${{esc(st.title)}}</h4><div class="byo-grid">${{opts}}</div></div>`;
    }}).join("");
    calc();
  }}

  mount.addEventListener("click", (e) => {{
    const btn = e.target.closest("[data-si]");
    if (!btn) return;
    const si = Number(btn.dataset.si);
    const oi = Number(btn.dataset.oi);
    const st = CFG.steps[si];
    if (st.type === "multi") {{
      const arr = state[si];
      const pos = arr.indexOf(oi);
      if (pos >= 0) arr.splice(pos, 1);
      else if (!st.max || arr.length < st.max) arr.push(oi);
      else if (window.studioToast) window.studioToast(`Limite de ${{st.max}} opções nesta etapa.`);
    }} else {{
      state[si] = [oi];
    }}
    if (window.studioSound) window.studioSound("tap");
    render();
  }});

  sendBtn.addEventListener("click", () => {{
    const sum = calc();
    const lines = [`Olá *${{CFG.brand}}*! Montei meu pedido personalizado:`, ""];
    (CFG.steps || []).forEach((st, si) => {{
      const picked = (state[si] || []).map((oi) => (st.options[oi] || {{}}).name).filter(Boolean);
      if (picked.length) lines.push(`• *${{st.title}}:* ${{picked.join(", ")}}`);
    }});
    lines.push("", `*Total:* ${{fmt(sum)}}`);
    const q = encodeURIComponent(lines.join("\\n"));
    if (window.studioSound) window.studioSound("success");
    window.open(CFG.wa ? `https://wa.me/${{CFG.wa}}?text=${{q}}` : `https://wa.me/?text=${{q}}`, "_blank");
  }});

  render();
}})();
"""

    elif block_id == "catalog_filter_compare":
        items = data.get("items") if isinstance(data.get("items"), list) and data.get("items") else [
            {"name": "Residencial Vista Park", "category": "Apartamento", "tag": "Centro", "price": 420000, "specs": {"Área": "78 m²", "Quartos": "3 (1 suíte)", "Vagas": "2 cobertas", "Entrega": "Pronto"}},
            {"name": "Casa Jardim Imperial", "category": "Casa", "tag": "Jardins", "price": 680000, "specs": {"Área": "165 m²", "Quartos": "3 suítes", "Vagas": "3 vagas", "Entrega": "Pronto"}},
            {"name": "Studio Smart Living", "category": "Studio", "tag": "Bela Vista", "price": 265000, "specs": {"Área": "38 m²", "Quartos": "1 suíte", "Vagas": "1 vaga", "Entrega": "Lançamento"}},
            {"name": "Cobertura Duplex Sky", "category": "Cobertura", "tag": "Alto Padrão", "price": 950000, "specs": {"Área": "210 m²", "Quartos": "4 suítes", "Vagas": "4 vagas", "Entrega": "Pronto"}},
        ]
        cfg = json.dumps({"items": items, "wa": wa, "brand": brand}, ensure_ascii=False).replace("</", "<\\/")
        cid = f"cfc_{section_index}"
        b_html = f"""
<section class="section" id="catalogo-avancado">
  <div class="container">
    <div class="section-head" data-reveal>
      <span class="eyebrow">{eyebrow or "Busca & Comparação"}</span>
      <h2 class="section-title">{title or "Encontre e Compare Opções"}</h2>
      <p class="section-sub">{subtitle or "Filtre por categoria e faixa de preço ou marque até 3 itens para comparar lado a lado."}</p>
    </div>
    <div class="s-card cfc-controls" data-reveal>
      <div class="cfc-cats" id="{cid}_cats"></div>
      <div class="cfc-price-wrap">
        <label>Preço máximo: <strong id="{cid}_maxLbl">—</strong></label>
        <input type="range" id="{cid}_range" min="0" max="100" value="100" />
      </div>
    </div>
    <div id="{cid}_grid" class="grid-auto cols-3" style="margin-top:16px;"></div>
    <div id="{cid}_cmpBar" class="s-card cfc-compare-bar" hidden>
      <span id="{cid}_cmpTxt">0 selecionados para comparar</span>
      <button type="button" class="btn btn-primary btn-sm" id="{cid}_openCmp">⚖️ Comparar Lado a Lado</button>
    </div>
    <div id="{cid}_cmpTable" class="s-card cfc-compare-table" hidden></div>
    <script type="application/json" id="{cid}_cfg">{cfg}</script>
  </div>
</section>"""
        js = f"""
(function initCatalogCompare() {{
  const cfgEl = document.getElementById("{cid}_cfg");
  if (!cfgEl) return;
  const CFG = JSON.parse(cfgEl.textContent || "{{}}");
  const items = CFG.items || [];
  const catsEl = document.getElementById("{cid}_cats");
  const rangeEl = document.getElementById("{cid}_range");
  const maxLbl = document.getElementById("{cid}_maxLbl");
  const grid = document.getElementById("{cid}_grid");
  const cmpBar = document.getElementById("{cid}_cmpBar");
  const cmpTxt = document.getElementById("{cid}_cmpTxt");
  const cmpTable = document.getElementById("{cid}_cmpTable");
  const openCmp = document.getElementById("{cid}_openCmp");
  const esc = (s) => String(s || "").replace(/[&<>"']/g, (c) => ({{ "&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;","'":"&#39;" }}[c]));
  const fmt = (v) => "R$ " + Number(v || 0).toLocaleString("pt-BR", {{ minimumFractionDigits: 2, maximumFractionDigits: 2 }});

  const prices = items.map((x) => Number(x.price || 0));
  const maxP = Math.max(...prices, 100);
  const minP = Math.min(...prices, 0);
  rangeEl.min = String(minP);
  rangeEl.max = String(maxP);
  rangeEl.value = String(maxP);
  let activeCat = "Todos";
  const selected = new Set();

  const cats = ["Todos", ...Array.from(new Set(items.map((x) => x.category || "Geral")))];

  function render() {{
    const cap = Number(rangeEl.value);
    maxLbl.textContent = fmt(cap);
    catsEl.innerHTML = cats.map((c) => `<button type="button" class="cat-pill ${{c === activeCat ? "active" : ""}}" data-cfcat="${{esc(c)}}">${{esc(c)}}</button>`).join("");
    const visible = items.filter((it) => (activeCat === "Todos" || (it.category || "Geral") === activeCat) && Number(it.price || 0) <= cap);
    grid.innerHTML = visible.map((it) => {{
      const idx = items.indexOf(it);
      const specsHtml = Object.entries(it.specs || {{}}).slice(0, 4).map(([k, v]) => `<div><span>${{esc(k)}}</span><strong>${{esc(v)}}</strong></div>`).join("");
      const chk = selected.has(idx) ? "checked" : "";
      const waMsg = encodeURIComponent(`Olá ${{CFG.brand}}! Tenho interesse em: ${{it.name}} (${{fmt(it.price)}})`);
      const waHref = CFG.wa ? `https://wa.me/${{CFG.wa}}?text=${{waMsg}}` : `https://wa.me/?text=${{waMsg}}`;
      return `
        <article class="s-card cfc-card">
          <div class="cfc-top"><span class="tag-pill">${{esc(it.category || "Destaque")}}</span>${{it.tag ? `<span class="tag-pill green">${{esc(it.tag)}}</span>` : ""}}</div>
          <h3>${{esc(it.name)}}</h3>
          <div class="cfc-price">${{fmt(it.price)}}</div>
          <div class="cfc-specs">${{specsHtml}}</div>
          <div class="cfc-actions">
            <label class="cfc-chk"><input type="checkbox" data-cmp-idx="${{idx}}" ${{chk}} /> Comparar</label>
            <a class="btn btn-primary btn-sm" href="${{waHref}}" target="_blank" rel="noopener">Tenho interesse</a>
          </div>
        </article>`;
    }}).join("") || `<p style="color:var(--muted);">Nenhuma opção nessa faixa de preço.</p>`;
    cmpBar.hidden = selected.size < 2;
    cmpTxt.textContent = `${{selected.size}} opções selecionadas para comparar`;
  }}

  catsEl.addEventListener("click", (e) => {{
    const b = e.target.closest("[data-cfcat]");
    if (!b) return;
    activeCat = b.dataset.cfcat;
    render();
  }});
  rangeEl.addEventListener("input", render);
  grid.addEventListener("change", (e) => {{
    const cb = e.target.closest("[data-cmp-idx]");
    if (!cb) return;
    const idx = Number(cb.dataset.cmpIdx);
    if (cb.checked) {{
      if (selected.size >= 3) {{ cb.checked = false; if (window.studioToast) window.studioToast("Compare até 3 opções por vez."); return; }}
      selected.add(idx);
    }} else {{
      selected.delete(idx);
    }}
    cmpBar.hidden = selected.size < 2;
    cmpTxt.textContent = `${{selected.size}} opções selecionadas para comparar`;
  }});

  openCmp.addEventListener("click", () => {{
    const chosen = Array.from(selected).map((i) => items[i]).filter(Boolean);
    if (chosen.length < 2) return;
    const allKeys = Array.from(new Set(chosen.flatMap((c) => Object.keys(c.specs || {{}}))));
    const head = `<tr><th>Característica</th>${{chosen.map((c) => `<th>${{esc(c.name)}}</th>`).join("")}}</tr>`;
    const priceRow = `<tr><td><strong>Valor</strong></td>${{chosen.map((c) => `<td><strong style="color:var(--primary)">${{fmt(c.price)}}</strong></td>`).join("")}}</tr>`;
    const rows = allKeys.map((k) => `<tr><td>${{esc(k)}}</td>${{chosen.map((c) => `<td>${{esc((c.specs || {{}})[k] || "—")}}</td>`).join("")}}</tr>`).join("");
    cmpTable.hidden = false;
    cmpTable.innerHTML = `<div class="table-scroll"><table class="studio-table"><thead>${{head}}</thead><tbody>${{priceRow}}${{rows}}</tbody></table></div>`;
    cmpTable.scrollIntoView({{ behavior: "smooth", block: "nearest" }});
  }});

  render();
}})();
"""
    else:
        return "", "", ""

    css = """
/* === Comércio Pro: Monte o Seu & Catálogo Comparador === */
.byo-shell { display: flex; flex-direction: column; gap: 20px; }
.byo-step h4 { font-size: 15px; margin-bottom: 10px; color: var(--primary); }
.byo-grid { display: grid; grid-template-columns: repeat(auto-fill, minmax(150px, 1fr)); gap: 9px; }
.byo-opt {
  text-align: left; padding: 11px 12px; border-radius: 12px; border: 1px solid var(--border-strong);
  background: var(--surface-2); color: var(--text); cursor: pointer; display: flex; flex-direction: column; gap: 3px;
  font-size: 13px; font-weight: 700; transition: all 0.2s ease;
}
.byo-opt small { font-size: 11.5px; color: var(--muted); font-weight: 600; }
.byo-opt.active { border-color: var(--primary); background: rgba(var(--primary-rgb), 0.16); color: var(--text); box-shadow: 0 0 0 1px var(--primary); }
.byo-footer { display: flex; flex-wrap: wrap; align-items: center; justify-content: space-between; gap: 12px; padding-top: 14px; border-top: 1px solid var(--border); }
.byo-lbl { display: block; font-size: 11.5px; color: var(--muted); text-transform: uppercase; }
.byo-total { font-size: 24px; color: var(--primary); font-family: var(--font-heading); }

.cfc-controls { display: flex; flex-direction: column; gap: 14px; }
.cfc-cats { display: flex; flex-wrap: wrap; gap: 8px; }
.cfc-price-wrap { display: flex; flex-direction: column; gap: 6px; font-size: 13.5px; }
.cfc-price-wrap input[type="range"] { width: 100%; accent-color: var(--primary); }
.cfc-card { display: flex; flex-direction: column; gap: 10px; }
.cfc-top { display: flex; justify-content: space-between; gap: 6px; flex-wrap: wrap; }
.cfc-price { font-size: 20px; font-weight: 800; color: var(--primary); }
.cfc-specs { display: grid; grid-template-columns: 1fr 1fr; gap: 8px; padding: 10px; border-radius: 10px; background: var(--surface-2); font-size: 12px; }
.cfc-specs span { display: block; color: var(--muted); font-size: 11px; }
.cfc-actions { display: flex; justify-content: space-between; align-items: center; gap: 8px; margin-top: auto; padding-top: 6px; }
.cfc-chk { display: inline-flex; align-items: center; gap: 6px; font-size: 12.5px; cursor: pointer; }
.cfc-compare-bar { margin-top: 16px; display: flex; flex-wrap: wrap; justify-content: space-between; align-items: center; gap: 10px; border-color: var(--primary); }
.cfc-compare-table { margin-top: 14px; }
"""
    return b_html, css, js
