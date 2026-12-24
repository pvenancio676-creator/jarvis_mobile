#!/usr/bin/env python3
"""
J.A.R.V.I.S. Super Studio - Blocos de Dashboard & Gráficos Animados
Inspirado em BorgUI & Evil Charts (100% SVG/JS puro, zero CDN pesado).
Blocos: kpi_cards, charts_section (Barras, Área/Linha e Donut), data_table, activity_feed
"""

import html
import json
from typing import Any, Dict, List, Tuple


def _render_sparkline(points: List[float]) -> str:
    if not points:
        points = [12, 18, 15, 24, 29, 26, 36]
    mn, mx = min(points), max(points)
    span = (mx - mn) or 1
    coords = []
    for i, val in enumerate(points):
        x = (i / max(1, len(points) - 1)) * 100
        y = 28 - ((val - mn) / span) * 24
        coords.append(f"{x:.1f},{y:.1f}")
    poly = " ".join(coords)
    return (
        f'<svg class="kpi-spark" viewBox="0 0 100 32" preserveAspectRatio="none">'
        f'<polyline fill="none" stroke="var(--primary)" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round" points="{poly}" />'
        f'</svg>'
    )


def render_dashboard_block(
    block_id: str,
    data: Dict[str, Any],
    blueprint: Dict[str, Any],
    theme: Dict[str, Any],
    section_index: int = 0,
) -> Tuple[str, str, str]:
    eyebrow = html.escape(str(data.get("eyebrow") or "Analytics"))
    title = html.escape(str(data.get("title") or ""))
    js = ""

    if block_id == "kpi_cards":
        kpis = data.get("kpis") if isinstance(data.get("kpis"), list) else [
            {"label": "Faturamento Mensal", "value": 48250, "prefix": "R$ ", "delta": "+18.4%", "up": True, "spark": [20, 28, 25, 35, 40, 48]},
            {"label": "Novos Pedidos", "value": 342, "delta": "+12.1%", "up": True, "spark": [12, 15, 19, 18, 26, 34]},
            {"label": "Ticket Médio", "value": 141, "prefix": "R$ ", "delta": "+5.6%", "up": True, "spark": [110, 118, 124, 130, 136, 141]},
            {"label": "Taxa de Conversão", "value": 4.8, "suffix": "%", "delta": "+0.9%", "up": True, "spark": [3.1, 3.4, 3.8, 4.1, 4.5, 4.8]},
        ]
        cards = []
        for i, k in enumerate(kpis[:4]):
            if not isinstance(k, dict):
                continue
            up = bool(k.get("up", True))
            delta_cls = "green" if up else "hot"
            spark = _render_sparkline(k.get("spark") if isinstance(k.get("spark"), list) else [])
            cards.append(f"""
            <article class="s-card kpi-card" data-reveal style="--delay:{i*70}ms">
              <div class="kpi-top">
                <span class="kpi-label">{html.escape(str(k.get("label","Métrica")))}</span>
                <span class="tag-pill {delta_cls}">{html.escape(str(k.get("delta","+10%")))}</span>
              </div>
              <div class="kpi-val" data-count-to="{k.get("value", 0)}" data-prefix="{html.escape(str(k.get("prefix","")))}" data-suffix="{html.escape(str(k.get("suffix","")))}">0</div>
              {spark}
            </article>""")
        b_html = f"""
<section class="section compact-sec" id="indicadores">
  <div class="container">
    {f'<div class="section-head left" data-reveal><span class="eyebrow">{eyebrow}</span><h2 class="section-title">{title}</h2></div>' if title else ''}
    <div class="grid-auto cols-4">{"".join(cards)}</div>
  </div>
</section>"""

    elif block_id == "charts_section":
        bar_data = data.get("bar_data") if isinstance(data.get("bar_data"), list) else [
            {"label": "Jan", "value": 42}, {"label": "Fev", "value": 58}, {"label": "Mar", "value": 51},
            {"label": "Abr", "value": 76}, {"label": "Mai", "value": 89}, {"label": "Jun", "value": 96},
        ]
        donut_data = data.get("donut_data") if isinstance(data.get("donut_data"), list) else [
            {"label": "WhatsApp", "value": 54},
            {"label": "Instagram", "value": 28},
            {"label": "Indicação", "value": 18},
        ]
        chart_cfg = json.dumps({"bar": bar_data, "donut": donut_data}, ensure_ascii=False).replace("</", "<\\/")
        b_html = f"""
<section class="section compact-sec" id="graficos">
  <div class="container">
    <div class="section-head left" data-reveal>
      <span class="eyebrow">{eyebrow}</span>
      <h2 class="section-title">{title or "Evolução & Distribuição"}</h2>
    </div>
    <div class="grid-auto cols-2">
      <div class="s-card chart-box" data-reveal="left">
        <h3>{html.escape(str(data.get("bar_title") or "Desempenho Mensal"))}</h3>
        <div id="evilBarChart" class="evil-bar-chart"></div>
      </div>
      <div class="s-card chart-box" data-reveal="right">
        <h3>{html.escape(str(data.get("donut_title") or "Origem dos Resultados"))}</h3>
        <div class="donut-layout">
          <svg id="evilDonutSvg" viewBox="0 0 160 160" class="evil-donut-svg"></svg>
          <div id="evilDonutLegend" class="donut-legend"></div>
        </div>
      </div>
    </div>
    <script type="application/json" id="studioChartData">{chart_cfg}</script>
  </div>
</section>"""
        js = """
(function initEvilCharts() {
  const el = document.getElementById("studioChartData");
  if (!el) return;
  const esc = (s) => String(s || "").replace(/[&<>"']/g, (c) => ({ "&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;","'":"&#39;" }[c]));
  const data = JSON.parse(el.textContent || "{}");
  const barWrap = document.getElementById("evilBarChart");
  if (barWrap && Array.isArray(data.bar)) {
    const maxV = Math.max(...data.bar.map((d) => Number(d.value) || 0), 1);
    barWrap.innerHTML = data.bar.map((d) => {
      const val = Number(d.value) || 0;
      const pct = Math.max(8, Math.round((val / maxV) * 100));
      return `
        <div class="ebar-col" title="${esc(d.label)}: ${val}">
          <span class="ebar-val">${val}</span>
          <div class="ebar-track"><div class="ebar-fill" style="height:${pct}%"></div></div>
          <span class="ebar-lbl">${esc(d.label)}</span>
        </div>`;
    }).join("");
  }
  const svg = document.getElementById("evilDonutSvg");
  const legend = document.getElementById("evilDonutLegend");
  if (svg && legend && Array.isArray(data.donut)) {
    const colors = ["var(--primary)", "var(--secondary)", "#10b981", "#f59e0b", "#ec4899"];
    const total = data.donut.reduce((a, b) => a + (Number(b.value) || 0), 0) || 1;
    const r = 56, c = 2 * Math.PI * r;
    let offset = 0;
    svg.innerHTML = data.donut.map((d, i) => {
      const frac = (Number(d.value) || 0) / total;
      const len = frac * c;
      const seg = `<circle cx="80" cy="80" r="${r}" fill="none" stroke="${colors[i % colors.length]}" stroke-width="18" stroke-dasharray="${len} ${c}" stroke-dashoffset="${-offset}" transform="rotate(-90 80 80)" />`;
      offset += len;
      return seg;
    }).join("") + `<text x="80" y="85" text-anchor="middle" fill="var(--text)" font-size="18" font-weight="800">${total}</text>`;
    legend.innerHTML = data.donut.map((d, i) => {
      const pct = Math.round(((Number(d.value) || 0) / total) * 100);
      return `<div class="dl-row"><span class="dl-dot" style="background:${colors[i % colors.length]}"></span><span>${esc(d.label)}</span><strong>${pct}%</strong></div>`;
    }).join("");
  }
})();
"""

    elif block_id == "data_table":
        columns = data.get("columns") if isinstance(data.get("columns"), list) else ["Item", "Status", "Valor"]
        rows = data.get("rows") if isinstance(data.get("rows"), list) else [
            ["Pedido #1042", "Concluído", "R$ 189,00"],
            ["Pedido #1043", "Em andamento", "R$ 94,50"],
            ["Pedido #1044", "Concluído", "R$ 245,00"],
        ]
        th = "".join(f"<th>{html.escape(str(c))}</th>" for c in columns)
        tr = "".join(
            "<tr>" + "".join(f"<td>{html.escape(str(cell))}</td>" for cell in row) + "</tr>"
            for row in rows if isinstance(row, list)
        )
        b_html = f"""
<section class="section compact-sec" id="tabela">
  <div class="container">
    <div class="s-card">
      <div class="table-top-bar">
        <h3>{title or "Registros Recentes"}</h3>
        <div style="display:flex;gap:8px;flex-wrap:wrap;align-items:center;">
          <input type="search" id="studioTableSearch" placeholder="Filtrar registros..." />
          <button type="button" class="btn btn-outline btn-sm" id="studioTableCsv">📥 CSV</button>
          <button type="button" class="btn btn-outline btn-sm" id="studioTablePdf">🖨️ PDF</button>
        </div>
      </div>
      <div class="table-scroll">
        <table class="studio-table" id="studioDataTable">
          <thead><tr>{th}</tr></thead>
          <tbody>{tr}</tbody>
        </table>
      </div>
    </div>
  </div>
</section>"""
        js = """
(function initDataTable() {
  const inp = document.getElementById("studioTableSearch");
  const tbl = document.getElementById("studioDataTable");
  if (!tbl) return;
  if (inp) {
    inp.addEventListener("input", () => {
      const q = inp.value.trim().toLowerCase();
      tbl.querySelectorAll("tbody tr").forEach((tr) => {
        tr.style.display = tr.textContent.toLowerCase().includes(q) ? "" : "none";
      });
    });
  }
  const csvBtn = document.getElementById("studioTableCsv");
  if (csvBtn) {
    csvBtn.addEventListener("click", () => {
      const rows = Array.from(tbl.querySelectorAll("tr")).map((tr) =>
        Array.from(tr.children).map((td) => '"' + String(td.textContent || "").replace(/"/g, '""') + '"').join(",")
      );
      const blob = new Blob([rows.join("\\n")], { type: "text/csv;charset=utf-8;" });
      const a = document.createElement("a");
      a.href = URL.createObjectURL(blob);
      a.download = "relatorio.csv";
      a.click();
    });
  }
  const pdfBtn = document.getElementById("studioTablePdf");
  if (pdfBtn) pdfBtn.addEventListener("click", () => window.print());
})();
"""

    elif block_id == "activity_feed":
        events = data.get("events") if isinstance(data.get("events"), list) else [
            {"time": "Agora", "text": "Novo cliente cadastrado via WhatsApp"},
            {"time": "14 min", "text": "Pagamento Pix confirmado automaticamente"},
            {"time": "1 hora", "text": "Meta semanal ultrapassada em 12%"},
        ]
        rows = "".join(
            f'<div class="af-row"><span class="af-dot"></span><div class="af-txt">{html.escape(str(e.get("text","")))}</div><span class="af-time">{html.escape(str(e.get("time","")))}</span></div>'
            for e in events if isinstance(e, dict)
        )
        b_html = f"""
<section class="section compact-sec">
  <div class="container">
    <div class="s-card">
      <h3 style="margin-bottom:14px;">{title or "Atividades Recentes"}</h3>
      <div class="af-list">{rows}</div>
    </div>
  </div>
</section>"""
    else:
        return "", "", ""

    css = """
/* === Dashboard & Evil Charts === */
.kpi-card { display: flex; flex-direction: column; gap: 8px; }
.kpi-top { display: flex; justify-content: space-between; align-items: center; gap: 6px; }
.kpi-label { font-size: 12.5px; color: var(--muted); font-weight: 600; }
.kpi-val { font-size: clamp(22px, 3vw, 30px); font-weight: 800; font-family: var(--font-heading); }
.kpi-spark { width: 100%; height: 32px; margin-top: 4px; }

.chart-box h3 { font-size: 17px; margin-bottom: 18px; }
.evil-bar-chart { display: flex; align-items: flex-end; gap: 10px; height: 190px; padding-top: 12px; }
.ebar-col { flex: 1; height: 100%; display: flex; flex-direction: column; align-items: center; gap: 6px; }
.ebar-val { font-size: 11px; color: var(--muted); font-weight: 700; }
.ebar-track { flex: 1; width: 100%; max-width: 38px; border-radius: 10px; background: var(--surface-2); display: flex; align-items: flex-end; overflow: hidden; }
.ebar-fill { width: 100%; border-radius: 10px; background: linear-gradient(180deg, var(--primary), var(--secondary)); transition: height 0.7s ease; }
.ebar-lbl { font-size: 11.5px; color: var(--muted); }

.donut-layout { display: flex; flex-wrap: wrap; align-items: center; justify-content: center; gap: 22px; }
.evil-donut-svg { width: 154px; height: 154px; flex-shrink: 0; }
.donut-legend { display: flex; flex-direction: column; gap: 10px; min-width: 150px; }
.dl-row { display: flex; align-items: center; gap: 8px; font-size: 13.5px; }
.dl-row strong { margin-left: auto; color: var(--primary); }
.dl-dot { width: 10px; height: 10px; border-radius: 50%; flex-shrink: 0; }

.table-top-bar { display: flex; flex-wrap: wrap; justify-content: space-between; align-items: center; gap: 10px; margin-bottom: 14px; }
.table-top-bar input {
  background: var(--bg); border: 1px solid var(--border-strong); border-radius: 10px;
  padding: 8px 12px; color: var(--text); font-size: 13.5px; outline: none;
}
.table-scroll { overflow-x: auto; }
.studio-table { width: 100%; border-collapse: collapse; font-size: 13.5px; }
.studio-table th, .studio-table td { text-align: left; padding: 11px 12px; border-bottom: 1px solid var(--border); white-space: nowrap; }
.studio-table th { color: var(--muted); font-size: 11.5px; text-transform: uppercase; letter-spacing: 0.8px; }

.af-list { display: flex; flex-direction: column; gap: 12px; }
.af-row { display: flex; align-items: center; gap: 12px; font-size: 13.5px; }
.af-dot { width: 9px; height: 9px; border-radius: 50%; background: var(--primary); box-shadow: 0 0 10px var(--primary); flex-shrink: 0; }
.af-txt { flex: 1; }
.af-time { font-size: 12px; color: var(--muted); }
"""
    return b_html, css, js
