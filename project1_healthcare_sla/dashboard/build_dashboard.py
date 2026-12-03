"""Generate Matplotlib overview PNG and interactive offline HTML5 dashboard for Project 1."""

from __future__ import annotations

import json
from pathlib import Path

import matplotlib.pyplot as plt
import pandas as pd

PROJ_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = PROJ_DIR / "data"
OUT_DIR = Path(__file__).resolve().parent


def build_charts_png(df: pd.DataFrame) -> None:
    plt.rcParams.update({"font.size": 9, "axes.edgecolor": "#CBD5E1", "axes.linewidth": 0.8})
    fig, axes = plt.subplots(2, 2, figsize=(13, 8.2), dpi=150)
    fig.patch.set_facecolor("#F8FAFC")
    fig.suptitle(
        "Healthcare Patient Support & SLA Analytics (Jul–Dec 2025 | N = 2,624 Tickets)",
        fontsize=13,
        fontweight="bold",
        color="#0F172A",
        y=0.97,
    )

    # 1. SLA Breach % by Category
    ax = axes[0, 0]
    cat_df = df.groupby("category").agg(breach=("sla_breached", "mean"), esc=("escalated", "mean")).sort_values("breach")
    bars = ax.barh(cat_df.index, cat_df["breach"] * 100, color=["#0D9488", "#2563EB", "#2563EB", "#F59E0B", "#DC2626"])
    ax.set_title("SLA Breach Rate (%) by Issue Category", fontweight="bold", color="#1E3A5F")
    ax.set_xlabel("SLA Breach %")
    ax.set_xlim(0, 75)
    for b in bars:
        w = b.get_width()
        ax.text(w + 1.2, b.get_y() + b.get_height() / 2, f"{w:.1f}%", va="center", fontsize=8.5, fontweight="bold")
    ax.grid(axis="x", linestyle="--", alpha=0.4)

    # 2. Channel Comparison (First Response & Breach %)
    ax = axes[0, 1]
    ch_df = df.groupby("channel").agg(resp=("first_response_mins", "mean"), breach=("sla_breached", "mean")).reindex(["Live Chat", "Phone", "Email"])
    x = range(len(ch_df))
    b1 = ax.bar([i - 0.18 for i in x], ch_df["resp"], width=0.36, label="Avg First Resp (mins)", color="#1E3A5F")
    b2 = ax.bar([i + 0.18 for i in x], ch_df["breach"] * 100, width=0.36, label="SLA Breach %", color="#F59E0B")
    ax.set_xticks(list(x))
    ax.set_xticklabels(ch_df.index)
    ax.set_title("Channel Speed vs. SLA Breach %", fontweight="bold", color="#1E3A5F")
    ax.legend(frameon=False, fontsize=8)
    for b in list(b1) + list(b2):
        h = b.get_height()
        ax.text(b.get_x() + b.get_width() / 2, h + 1.0, f"{h:.1f}", ha="center", fontsize=8)
    ax.set_ylim(0, 54)
    ax.grid(axis="y", linestyle="--", alpha=0.4)

    # 3. Shift & Tier SLA Breach %
    ax = axes[1, 0]
    sh_df = df.groupby(["shift", "tier"])["sla_breached"].mean().unstack() * 100
    short_idx = [s.split(" (")[0] for s in sh_df.index]
    x = range(len(short_idx))
    b1 = ax.bar([i - 0.18 for i in x], sh_df["Tier 1"], width=0.36, label="Tier 1", color="#2563EB")
    b2 = ax.bar([i + 0.18 for i in x], sh_df["Tier 2"], width=0.36, label="Tier 2", color="#0D9488")
    ax.set_xticks(list(x))
    ax.set_xticklabels(short_idx)
    ax.set_ylabel("SLA Breach %")
    ax.set_title("SLA Breach % by Shift & Tier (Evening Bottleneck)", fontweight="bold", color="#1E3A5F")
    ax.legend(frameon=False, fontsize=8)
    for b in list(b1) + list(b2):
        h = b.get_height()
        ax.text(b.get_x() + b.get_width() / 2, h + 0.8, f"{h:.1f}%", ha="center", fontsize=8)
    ax.set_ylim(0, 44)
    ax.grid(axis="y", linestyle="--", alpha=0.4)

    # 4. Business Impact: 30-Day Repeat Order %
    ax = axes[1, 1]
    imp_df = (
        df.groupby(["sla_breached", "escalated"])["repeat_order_30d"]
        .mean()
        .reset_index()
    )
    labels = []
    vals = []
    colors = []
    order_map = [
        (0, 0, "Within SLA\n(Not Escalated)", "#0D9488"),
        (0, 1, "Within SLA\n(Escalated)", "#2563EB"),
        (1, 0, "SLA Breached\n(Not Escalated)", "#F59E0B"),
        (1, 1, "SLA Breached\n(Escalated)", "#DC2626"),
    ]
    for br, esc, lbl, col in order_map:
        row = imp_df[(imp_df["sla_breached"] == br) & (imp_df["escalated"] == esc)]
        labels.append(lbl)
        vals.append(float(row["repeat_order_30d"].iloc[0]) * 100)
        colors.append(col)
    bars = ax.bar(labels, vals, color=colors, width=0.55)
    ax.set_ylabel("30-Day Repeat Order %")
    ax.set_title("Retention Impact: SLA Compliance Drives Repeat Orders", fontweight="bold", color="#1E3A5F")
    ax.set_ylim(0, 85)
    for b in bars:
        h = b.get_height()
        ax.text(b.get_x() + b.get_width() / 2, h + 1.5, f"{h:.1f}%", ha="center", fontsize=8.5, fontweight="bold")
    ax.grid(axis="y", linestyle="--", alpha=0.4)

    plt.tight_layout(rect=[0, 0, 1, 0.94])
    out_png = OUT_DIR / "overview_charts.png"
    fig.savefig(out_png, dpi=150)
    plt.close(fig)
    print(f"Wrote {out_png}")


def build_html_dashboard(df: pd.DataFrame) -> None:
    df = df.copy()
    df["year_month"] = df["created_at"].str.slice(0, 7)
    records = df[
        [
            "year_month",
            "channel",
            "category",
            "shift",
            "tier",
            "agent_name",
            "first_response_mins",
            "resolution_mins",
            "sla_breached",
            "escalated",
            "csat_score",
            "repeat_order_30d",
            "order_value_gbp",
        ]
    ].to_dict(orient="records")

    payload = json.dumps(records, separators=(",", ":"))
    html = f"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>Healthcare SLA & Patient Support Dashboard</title>
  <style>
    :root {{ --navy:#1E3A5F; --blue:#2563EB; --teal:#0D9488; --amber:#D97706; --red:#DC2626; --bg:#F1F5F9; --card:#FFFFFF; --text:#0F172A; --muted:#64748B; }}
    * {{ box-sizing:border-box; font-family: 'Segoe UI', system-ui, -apple-system, sans-serif; }}
    body {{ margin:0; background:var(--bg); color:var(--text); }}
    header {{ background:linear-gradient(135deg, #1E3A5F, #0F2942); color:#fff; padding:20px 28px; display:flex; flex-wrap:wrap; justify-content:space-between; align-items:center; gap:14px; }}
    header h1 {{ margin:0; font-size:20px; }}
    header p {{ margin:4px 0 0; font-size:13px; color:#CBD5E1; }}
    .filters {{ display:flex; flex-wrap:wrap; gap:10px; align-items:center; }}
    .filters select, .filters button {{ padding:7px 12px; border-radius:6px; border:1px solid #334155; background:#0F172A; color:#F8FAFC; font-size:13px; cursor:pointer; }}
    .filters button {{ background:var(--teal); border-color:var(--teal); font-weight:600; }}
    main {{ max-width:1280px; margin:20px auto; padding:0 20px 32px; }}
    .kpis {{ display:grid; grid-template-columns:repeat(auto-fit, minmax(180px, 1fr)); gap:14px; margin-bottom:18px; }}
    .kpi {{ background:var(--card); border-radius:10px; padding:16px; box-shadow:0 1px 3px rgba(0,0,0,0.08); border-top:4px solid var(--navy); }}
    .kpi .lbl {{ font-size:12px; color:var(--muted); text-transform:uppercase; letter-spacing:0.4px; }}
    .kpi .val {{ font-size:26px; font-weight:700; margin-top:6px; color:var(--text); }}
    .kpi .sub {{ font-size:12px; color:var(--muted); margin-top:4px; }}
    .grid {{ display:grid; grid-template-columns:repeat(auto-fit, minmax(460px, 1fr)); gap:16px; margin-bottom:18px; }}
    .card {{ background:var(--card); border-radius:10px; padding:18px; box-shadow:0 1px 3px rgba(0,0,0,0.08); }}
    .card h2 {{ margin:0 0 14px; font-size:15px; color:var(--navy); }}
    .bar-row {{ display:grid; grid-template-columns:165px 1fr 68px; align-items:center; gap:10px; margin-bottom:10px; font-size:13px; }}
    .bar-track {{ background:#E2E8F0; height:16px; border-radius:8px; overflow:hidden; }}
    .bar-fill {{ height:100%; border-radius:8px; transition:width .25s ease; }}
    table {{ width:100%; border-collapse:collapse; font-size:13px; }}
    th, td {{ padding:9px 10px; border-bottom:1px solid #E2E8F0; text-align:left; }}
    th {{ background:#F8FAFC; color:var(--navy); font-weight:600; }}
    .badge {{ display:inline-block; padding:2px 8px; border-radius:12px; font-size:11px; font-weight:600; }}
    .b-good {{ background:#CCFBF1; color:#0F766E; }}
    .b-warn {{ background:#FEF3C7; color:#B45309; }}
    .b-bad {{ background:#FEE2E2; color:#B91C1C; }}
  </style>
</head>
<body>
  <header>
    <div>
      <h1>Healthcare Patient Support &amp; SLA Analytics</h1>
      <p>Interactive Business Analyst Dashboard • Jul–Dec 2025 (UK Operations Dataset)</p>
    </div>
    <div class="filters">
      <select id="fMonth"><option value="ALL">All Months</option></select>
      <select id="fChannel"><option value="ALL">All Channels</option></select>
      <select id="fShift"><option value="ALL">All Shifts</option></select>
      <button id="btnReset">Reset Filters</button>
    </div>
  </header>
  <main>
    <section class="kpis" id="kpiRow"></section>
    <section class="grid">
      <div class="card">
        <h2>SLA Breach Rate (%) by Issue Category</h2>
        <div id="catChart"></div>
      </div>
      <div class="card">
        <h2>Channel Speed vs. SLA Breach %</h2>
        <div id="chChart"></div>
      </div>
      <div class="card">
        <h2>30-Day Repeat Order Rate by SLA &amp; Escalation</h2>
        <div id="retChart"></div>
      </div>
      <div class="card">
        <h2>Shift &amp; Tier Bottleneck (SLA Breach %)</h2>
        <div id="shiftChart"></div>
      </div>
    </section>
    <section class="card">
      <h2>Agent SLA &amp; CSAT Scorecard</h2>
      <div style="overflow-x:auto;">
        <table>
          <thead><tr><th>Agent</th><th>Shift</th><th>Tier</th><th>Tickets</th><th>SLA Compliance %</th><th>Avg Resolution (m)</th><th>Avg CSAT</th></tr></thead>
          <tbody id="agentTable"></tbody>
        </table>
      </div>
    </section>
  </main>
  <script>
    const DATA = {payload};
    const fMonth = document.getElementById('fMonth');
    const fChannel = document.getElementById('fChannel');
    const fShift = document.getElementById('fShift');

    function populateSelect(el, vals) {{
      [...new Set(vals)].sort().forEach(v => {{
        const o = document.createElement('option'); o.value = v; o.textContent = v; el.appendChild(o);
      }});
    }}
    populateSelect(fMonth, DATA.map(d => d.year_month));
    populateSelect(fChannel, DATA.map(d => d.channel));
    populateSelect(fShift, DATA.map(d => d.shift));

    function avg(arr, key) {{ return arr.length ? arr.reduce((s, r) => s + r[key], 0) / arr.length : 0; }}
    function pct(arr, key) {{ return arr.length ? (100 * arr.reduce((s, r) => s + r[key], 0) / arr.length) : 0; }}

    function renderBars(elId, rows, colorFn, maxVal=100, suffix='%') {{
      const el = document.getElementById(elId);
      el.innerHTML = rows.map(r => `
        <div class="bar-row">
          <div>${{r.label}}</div>
          <div class="bar-track"><div class="bar-fill" style="width:${{Math.min(100, (r.val / maxVal)*100).toFixed(1)}}%;background:${{colorFn(r.val)}}"></div></div>
          <div style="text-align:right;font-weight:600">${{r.val.toFixed(1)}}${{suffix}}</div>
        </div>
      `).join('');
    }}

    function update() {{
      const m = fMonth.value, c = fChannel.value, s = fShift.value;
      const rows = DATA.filter(d => (m==='ALL'||d.year_month===m) && (c==='ALL'||d.channel===c) && (s==='ALL'||d.shift===s));
      const n = rows.length;
      const comp = 100 - pct(rows, 'sla_breached');
      const esc = pct(rows, 'escalated');
      const fr = avg(rows, 'first_response_mins');
      const csat = avg(rows, 'csat_score');
      const rep = pct(rows, 'repeat_order_30d');

      document.getElementById('kpiRow').innerHTML = `
        <div class="kpi"><div class="lbl">Total Tickets</div><div class="val">${{n.toLocaleString()}}</div><div class="sub">Filtered slice</div></div>
        <div class="kpi" style="border-color:var(--teal)"><div class="lbl">SLA Compliance</div><div class="val">${{comp.toFixed(1)}}%</div><div class="sub">Target &ge; 85.0%</div></div>
        <div class="kpi" style="border-color:var(--amber)"><div class="lbl">Escalation Rate</div><div class="val">${{esc.toFixed(1)}}%</div><div class="sub">Tier-2 handoffs</div></div>
        <div class="kpi" style="border-color:var(--blue)"><div class="lbl">Avg First Response</div><div class="val">${{fr.toFixed(1)}}m</div><div class="sub">Target &le; 15.0m</div></div>
        <div class="kpi"><div class="lbl">Avg CSAT</div><div class="val">${{csat.toFixed(2)}}</div><div class="sub">Out of 5.00</div></div>
        <div class="kpi" style="border-color:var(--teal)"><div class="lbl">30-Day Repeat Rate</div><div class="val">${{rep.toFixed(1)}}%</div><div class="sub">Linked order retention</div></div>
      `;

      const cats = [...new Set(rows.map(r => r.category))].map(cat => {{
        const sub = rows.filter(r => r.category === cat);
        return {{ label: `${{cat}} (${{sub.length}})`, val: pct(sub, 'sla_breached') }};
      }}).sort((a,b) => b.val - a.val);
      renderBars('catChart', cats, v => v > 40 ? 'var(--red)' : (v > 20 ? 'var(--amber)' : 'var(--teal)'), 70);

      const chs = ['Live Chat', 'Phone', 'Email'].map(ch => {{
        const sub = rows.filter(r => r.channel === ch);
        return {{ label: `${{ch}} (FR ${{avg(sub,'first_response_mins').toFixed(1)}}m)`, val: pct(sub, 'sla_breached') }};
      }});
      renderBars('chChart', chs, v => v > 35 ? 'var(--red)' : (v > 20 ? 'var(--amber)' : 'var(--teal)'), 60);

      const retGroups = [
        {{ label: 'Within SLA / No Esc', fn: r => r.sla_breached===0 && r.escalated===0 }},
        {{ label: 'Within SLA / Escalated', fn: r => r.sla_breached===0 && r.escalated===1 }},
        {{ label: 'Breached / No Esc', fn: r => r.sla_breached===1 && r.escalated===0 }},
        {{ label: 'Breached / Escalated', fn: r => r.sla_breached===1 && r.escalated===1 }},
      ].map(g => ({{ label: g.label, val: pct(rows.filter(g.fn), 'repeat_order_30d') }}));
      renderBars('retChart', retGroups, v => v >= 65 ? 'var(--teal)' : (v >= 45 ? 'var(--amber)' : 'var(--red)'), 85);

      const shiftGroups = [...new Set(rows.map(r => `${{r.shift.split(' (')[0]}} (${{r.tier}})`))].sort().map(lbl => {{
        const sub = rows.filter(r => `${{r.shift.split(' (')[0]}} (${{r.tier}})` === lbl);
        return {{ label: lbl, val: pct(sub, 'sla_breached') }};
      }}).sort((a,b) => b.val - a.val);
      renderBars('shiftChart', shiftGroups, v => v > 32 ? 'var(--red)' : (v > 24 ? 'var(--amber)' : 'var(--blue)'), 45);

      const agents = [...new Set(rows.map(r => r.agent_name))].map(name => {{
        const sub = rows.filter(r => r.agent_name === name);
        const compPct = 100 - pct(sub, 'sla_breached');
        return {{
          name, shift: sub[0].shift.split(' (')[0], tier: sub[0].tier,
          cnt: sub.length, comp: compPct, res: avg(sub, 'resolution_mins'), csat: avg(sub, 'csat_score')
        }};
      }}).sort((a,b) => b.csat - a.csat);

      document.getElementById('agentTable').innerHTML = agents.map(a => {{
        const cls = a.comp >= 75 ? 'b-good' : (a.comp >= 68 ? 'b-warn' : 'b-bad');
        return `<tr>
          <td><strong>${{a.name}}</strong></td><td>${{a.shift}}</td><td>${{a.tier}}</td>
          <td>${{a.cnt}}</td><td><span class="badge ${{cls}}">${{a.comp.toFixed(1)}}%</span></td>
          <td>${{a.res.toFixed(1)}}</td><td>${{a.csat.toFixed(2)}}</td>
        </tr>`;
      }}).join('');
    }}

    [fMonth, fChannel, fShift].forEach(el => el.addEventListener('change', update));
    document.getElementById('btnReset').addEventListener('click', () => {{
      fMonth.value = 'ALL'; fChannel.value = 'ALL'; fShift.value = 'ALL'; update();
    }});
    update();
  </script>
</body>
</html>"""
    out_html = OUT_DIR / "index.html"
    out_html.write_text(html, encoding="utf-8")
    print(f"Wrote {out_html}")


def main() -> None:
    tickets = pd.read_csv(DATA_DIR / "tickets.csv")
    agents = pd.read_csv(DATA_DIR / "agents.csv")
    orders = pd.read_csv(DATA_DIR / "orders.csv")
    merged = tickets.merge(agents, on="agent_id", how="left").merge(
        orders[["ticket_id", "order_value_gbp", "repeat_order_30d"]], on="ticket_id", how="left"
    )
    build_charts_png(merged)
    build_html_dashboard(merged)


if __name__ == "__main__":
    main()
