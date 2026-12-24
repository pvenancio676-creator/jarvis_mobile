#!/usr/bin/env python3
"""
J.A.R.V.I.S. Super Studio Neural - Mini-Sistemas & Utilitários Web (Fase 5 - Bloco 5)
- receipt_builder: Gerador de Recibo / Orçamento Imprimível em PDF (com itens dinâmicos + total + print)
- job_triage_form: Formulário de Triagem / Vagas ("Trabalhe Conosco") integrado ao WhatsApp
"""

import html
import json
from typing import Any, Dict, Tuple


def render_system_block(
    block_id: str,
    data: Dict[str, Any],
    blueprint: Dict[str, Any],
    theme: Dict[str, Any],
    section_index: int = 0,
) -> Tuple[str, str, str]:
    eyebrow = html.escape(str(data.get("eyebrow") or "Ferramenta Online"))
    title = html.escape(str(data.get("title") or ""))
    subtitle = html.escape(str(data.get("subtitle") or ""))
    wa = str(blueprint.get("whatsapp") or "")
    brand = str(blueprint.get("name") or "Empresa")
    js = ""

    if block_id == "receipt_builder":
        rid = f"rcp_{section_index}"
        doc_title = html.escape(str(data.get("doc_title") or "Orçamento / Recibo Oficial"))
        b_html = f"""
<section class="section" id="recibo">
  <div class="container">
    <div class="section-head" data-reveal>
      <span class="eyebrow">{eyebrow or "Documento Imprimível"}</span>
      <h2 class="section-title">{title or "Gerador de Orçamento & Recibo em PDF"}</h2>
      <p class="section-sub">{subtitle or "Preencha os itens abaixo e toque em Salvar PDF / Imprimir."}</p>
    </div>
    <div class="s-card rcp-paper" id="{rid}_paper" data-reveal>
      <div class="rcp-head">
        <div><strong>{html.escape(brand)}</strong><small>{doc_title}</small></div>
        <span id="{rid}_date" class="tag-pill"></span>
      </div>
      <div class="booking-grid" style="margin-top:14px;">
        <div class="bf-field"><label>Cliente</label><input type="text" id="{rid}_cli" placeholder="Nome do cliente" /></div>
        <div class="bf-field"><label>Referência / Observação</label><input type="text" id="{rid}_ref" placeholder="Ex: Criação de site + hospedagem" /></div>
      </div>
      <div id="{rid}_rows" class="rcp-rows"></div>
      <div class="hero-actions" style="margin-top:12px;">
        <button type="button" class="btn btn-outline btn-sm" id="{rid}_add">+ Adicionar Item</button>
      </div>
      <div class="rcp-total-bar">
        <span>Total Geral</span>
        <strong id="{rid}_total">R$ 0,00</strong>
      </div>
      <div class="hero-actions rcp-print-hide" style="margin-top:14px;">
        <button type="button" class="btn btn-primary" id="{rid}_print">🖨️ Salvar PDF / Imprimir</button>
        <button type="button" class="btn btn-outline" id="{rid}_wa">📲 Enviar Resumo no WhatsApp</button>
      </div>
    </div>
  </div>
</section>"""
        wa_js = json.dumps(wa).replace("</", "<\\/")
        brand_js = json.dumps(brand).replace("</", "<\\/")
        js = f"""
(function initReceiptBuilder() {{
  const rowsWrap = document.getElementById("{rid}_rows");
  const totalEl = document.getElementById("{rid}_total");
  const dateEl = document.getElementById("{rid}_date");
  if (!rowsWrap) return;
  dateEl.textContent = new Date().toLocaleDateString("pt-BR");
  const fmt = (v) => "R$ " + Number(v || 0).toFixed(2).replace(".", ",");
  const items = [{{ desc: "Serviço Principal", qty: 1, price: 297 }}];

  function calc() {{
    const t = items.reduce((a, x) => a + (Number(x.qty) || 0) * (Number(x.price) || 0), 0);
    totalEl.textContent = fmt(t);
    return t;
  }}

  function render() {{
    rowsWrap.innerHTML = items.map((it, i) => `
      <div class="rcp-row">
        <input type="text" data-rf="desc" data-ri="${{i}}" value="${{String(it.desc).replace(/"/g, "&quot;")}}" placeholder="Descrição" />
        <input type="number" data-rf="qty" data-ri="${{i}}" value="${{it.qty}}" min="1" style="max-width:74px;" />
        <input type="number" data-rf="price" data-ri="${{i}}" value="${{it.price}}" step="0.01" style="max-width:110px;" />
        <button type="button" class="rcp-del" data-rdel="${{i}}">✕</button>
      </div>`).join("");
    calc();
  }}

  rowsWrap.addEventListener("input", (e) => {{
    const i = Number(e.target.dataset.ri);
    const f = e.target.dataset.rf;
    if (isNaN(i) || !f) return;
    items[i][f] = f === "desc" ? e.target.value : Number(e.target.value || 0);
    calc();
  }});
  rowsWrap.addEventListener("click", (e) => {{
    const d = e.target.closest("[data-rdel]");
    if (!d || items.length <= 1) return;
    items.splice(Number(d.dataset.rdel), 1);
    render();
  }});
  document.getElementById("{rid}_add").addEventListener("click", () => {{
    items.push({{ desc: "Item adicional", qty: 1, price: 50 }});
    render();
  }});
  document.getElementById("{rid}_print").addEventListener("click", () => window.print());
  document.getElementById("{rid}_wa").addEventListener("click", () => {{
    const cli = document.getElementById("{rid}_cli").value.trim() || "Cliente";
    const t = calc();
    const lines = [
      `*${{ {brand_js} }} — Orçamento / Recibo*`,
      `Cliente: ${{cli}}`,
      "",
      ...items.map((x) => `• ${{x.qty}}x ${{x.desc}} — ${{fmt(x.qty * x.price)}}`),
      "",
      `*Total: ${{fmt(t)}}*`,
    ];
    const q = encodeURIComponent(lines.join("\\n"));
    const wa = {wa_js};
    window.open(wa ? `https://wa.me/${{wa}}?text=${{q}}` : `https://wa.me/?text=${{q}}`, "_blank");
  }});
  render();
}})();
"""

    elif block_id == "job_triage_form":
        jid = f"job_{section_index}"
        roles = data.get("roles") if isinstance(data.get("roles"), list) and data.get("roles") else [
            "Atendimento / Vendas", "Operacional / Produção", "Entregador / Logística", "Administrativo",
        ]
        opts = "".join(f'<option value="{html.escape(str(r))}">{html.escape(str(r))}</option>' for r in roles)
        b_html = f"""
<section class="section" id="trabalhe-conosco">
  <div class="container">
    <div class="section-head" data-reveal>
      <span class="eyebrow">{eyebrow or "Carreiras & Triagem"}</span>
      <h2 class="section-title">{title or "Trabalhe Conosco / Envie sua Candidatura"}</h2>
      <p class="section-sub">{subtitle or "Preencha seus dados abaixo para encaminharmos sua ficha diretamente ao RH no WhatsApp."}</p>
    </div>
    <form class="s-card booking-card" id="{jid}_form" data-reveal>
      <div class="booking-grid">
        <div class="bf-field"><label>Nome completo</label><input type="text" id="{jid}_name" required placeholder="Seu nome" /></div>
        <div class="bf-field"><label>Vaga / Área</label><select id="{jid}_role">{opts}</select></div>
        <div class="bf-field"><label>Experiência</label><input type="text" id="{jid}_exp" placeholder="Ex: 2 anos na área" required /></div>
      </div>
      <div class="bf-field"><label>Disponibilidade & Observações</label><input type="text" id="{jid}_obs" placeholder="Ex: Início imediato, turno integral" /></div>
      <button type="submit" class="btn btn-primary full-w">📲 Enviar Ficha no WhatsApp</button>
    </form>
  </div>
</section>"""
        wa_js = json.dumps(wa).replace("</", "<\\/")
        brand_js = json.dumps(brand).replace("</", "<\\/")
        js = f"""
(function initJobTriage() {{
  const f = document.getElementById("{jid}_form");
  if (!f) return;
  f.addEventListener("submit", (e) => {{
    e.preventDefault();
    const nm = document.getElementById("{jid}_name").value.trim();
    const rl = document.getElementById("{jid}_role").value;
    const ex = document.getElementById("{jid}_exp").value.trim();
    const ob = document.getElementById("{jid}_obs").value.trim();
    const q = encodeURIComponent(`Olá *${{ {brand_js} }}*! Envio minha ficha para *${{rl}}*:\\n• Nome: ${{nm}}\\n• Experiência: ${{ex}}${{ob ? "\\n• Obs: " + ob : ""}}`);
    const wa = {wa_js};
    window.open(wa ? `https://wa.me/${{wa}}?text=${{q}}` : `https://wa.me/?text=${{q}}`, "_blank");
  }});
}})();
"""
    else:
        return "", "", ""

    css = """
/* === Mini-Sistemas: Recibo PDF & Triagem === */
.rcp-paper { max-width: 780px; margin: 0 auto; }
.rcp-head { display: flex; justify-content: space-between; align-items: center; gap: 10px; border-bottom: 1px solid var(--border); padding-bottom: 12px; }
.rcp-head strong { display: block; font-size: 19px; font-family: var(--font-heading); }
.rcp-head small { color: var(--muted); font-size: 12.5px; }
.rcp-rows { display: flex; flex-direction: column; gap: 8px; margin-top: 14px; }
.rcp-row { display: flex; flex-wrap: wrap; gap: 8px; align-items: center; }
.rcp-row input { flex: 1; min-width: 90px; padding: 9px 11px; border-radius: 10px; border: 1px solid var(--border-strong); background: var(--bg); color: var(--text); font-size: 13.5px; }
.rcp-del { width: 34px; height: 34px; border-radius: 9px; border: 1px solid rgba(239,68,68,0.4); background: rgba(239,68,68,0.12); color: #f87171; cursor: pointer; }
.rcp-total-bar { margin-top: 16px; padding-top: 12px; border-top: 1px solid var(--border); display: flex; justify-content: space-between; align-items: center; font-size: 15px; }
.rcp-total-bar strong { font-size: 24px; color: var(--primary); font-family: var(--font-heading); }
@media print { .rcp-print-hide, .rcp-del { display: none !important; } .rcp-paper { border: none !important; box-shadow: none !important; } }
"""
    return b_html, css, js
