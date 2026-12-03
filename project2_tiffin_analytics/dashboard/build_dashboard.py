"""Generate Matplotlib overview PNG and interactive offline HTML5 dashboard for Project 2."""

from __future__ import annotations

import json
from pathlib import Path

import matplotlib.pyplot as plt
import pandas as pd

PROJ_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = PROJ_DIR / "data"
OUT_DIR = Path(__file__).resolve().parent


def build_charts_png(orders: pd.DataFrame, funnel: pd.DataFrame) -> None:
    plt.rcParams.update({"font.size": 9, "axes.edgecolor": "#CBD5E1", "axes.linewidth": 0.8})
    fig, axes = plt.subplots(2, 2, figsize=(13, 8.2), dpi=150)
    fig.patch.set_facecolor("#FFFBEB")
    fig.suptitle(
        "TiffinBox Delivery — Funnel, Payment Reliability & Unit Economics (Jul–Dec 2025)",
        fontsize=13,
        fontweight="bold",
        color="#1E3A8A",
        y=0.97,
    )

    # 1. E-Commerce Funnel
    ax = axes[0, 0]
    steps = [
        ("Site Visits", int(funnel["visited_site"].sum())),
        ("Menu Views", int(funnel["viewed_menu"].sum())),
        ("Cart Adds", int(funnel["added_to_cart"].sum())),
        ("Checkout Starts", int(funnel["started_checkout"].sum())),
        ("Orders Completed", int(funnel["completed_order"].sum())),
    ]
    labels = [s[0] for s in steps][::-1]
    vals = [s[1] for s in steps][::-1]
    bars = ax.barh(labels, vals, color=["#059669", "#2563EB", "#1E3A8A", "#D97706", "#B45309"])
    ax.set_title("Web Conversion Funnel (53.3% Overall)", fontweight="bold", color="#1E3A8A")
    ax.set_xlim(0, 7200)
    for b in bars:
        w = b.get_width()
        ax.text(w + 90, b.get_y() + b.get_height() / 2, f"{int(w):,}", va="center", fontsize=8.5, fontweight="bold")
    ax.grid(axis="x", linestyle="--", alpha=0.4)

    # 2. Payment Method Cancellation Rate %
    ax = axes[0, 1]
    pay_df = (
        orders.assign(is_cancel=(orders["order_status"] == "Cancelled").astype(int))
        .groupby("payment_method")
        .agg(cancel_rate=("is_cancel", "mean"), rev=("net_revenue_inr", "sum"))
        .reindex(["GPay", "PhonePe", "COD"])
    )
    bars = ax.bar(pay_df.index, pay_df["cancel_rate"] * 100, color=["#059669", "#2563EB", "#DC2626"], width=0.5)
    ax.set_title("Order Cancellation Rate % by Payment Method", fontweight="bold", color="#1E3A8A")
    ax.set_ylabel("Cancellation Rate %")
    ax.set_ylim(0, 23)
    for b in bars:
        h = b.get_height()
        ax.text(b.get_x() + b.get_width() / 2, h + 0.5, f"{h:.2f}%", ha="center", fontsize=8.5, fontweight="bold")
    ax.grid(axis="y", linestyle="--", alpha=0.4)

    # 3. Monthly Checkout Success % (Spotting Oct PhonePe Dip)
    ax = axes[1, 0]
    f_pay = funnel[funnel["selected_payment"].isin(["GPay", "PhonePe", "COD"])].copy()
    f_pay["ym"] = f_pay["session_date"].str.slice(0, 7)
    piv = f_pay.groupby(["ym", "selected_payment"]).agg(st=("started_checkout", "sum"), comp=("completed_order", "sum"))
    piv["rate"] = (piv["comp"] / piv["st"]) * 100
    piv_u = piv["rate"].unstack()
    for col, col_hex in [("GPay", "#059669"), ("PhonePe", "#1E3A8A"), ("COD", "#D97706")]:
        ax.plot(piv_u.index, piv_u[col], marker="o", linewidth=2.2, label=col, color=col_hex)
    ax.set_title("Monthly Checkout Success % (Oct PhonePe Dip)", fontweight="bold", color="#1E3A8A")
    ax.set_ylabel("Checkout Success %")
    ax.set_ylim(68, 95)
    ax.legend(frameon=False, fontsize=8)
    ax.grid(linestyle="--", alpha=0.4)

    # 4. Zone & Meal Plan Contribution Margin %
    ax = axes[1, 1]
    orders = orders.copy()
    orders["contrib"] = orders["net_revenue_inr"] - orders["food_cost_inr"] - orders["delivery_cost_inr"]
    zn = orders.groupby("zone").agg(rev=("net_revenue_inr", "sum"), con=("contrib", "sum"))
    zn["margin"] = (zn["con"] / zn["rev"]) * 100
    zn = zn.sort_values("margin")
    bars = ax.barh(zn.index, zn["margin"], color=["#DC2626", "#D97706", "#2563EB", "#059669"])
    ax.set_title("Zone Contribution Margin % (Zirakpur Delivery Drag)", fontweight="bold", color="#1E3A8A")
    ax.set_xlabel("Margin %")
    ax.set_xlim(0, 45)
    for b in bars:
        w = b.get_width()
        ax.text(w + 0.6, b.get_y() + b.get_height() / 2, f"{w:.1f}%", va="center", fontsize=8.5, fontweight="bold")
    ax.grid(axis="x", linestyle="--", alpha=0.4)

    plt.tight_layout(rect=[0, 0, 1, 0.94])
    out_png = OUT_DIR / "overview_charts.png"
    fig.savefig(out_png, dpi=150)
    plt.close(fig)
    print(f"Wrote {out_png}")


def build_html_dashboard(orders: pd.DataFrame, funnel: pd.DataFrame) -> None:
    orders = orders.copy()
    orders["ym"] = orders["order_date"].str.slice(0, 7)
    orders["contrib"] = (orders["net_revenue_inr"] - orders["food_cost_inr"] - orders["delivery_cost_inr"]).round(2)
    ord_records = orders[
        ["ym", "zone", "meal_plan", "payment_method", "order_status", "net_revenue_inr", "delivery_cost_inr", "contrib"]
    ].to_dict(orient="records")

    funnel = funnel.copy()
    funnel["ym"] = funnel["session_date"].str.slice(0, 7)
    fun_records = funnel[
        ["ym", "zone", "selected_payment", "visited_site", "viewed_menu", "added_to_cart", "started_checkout", "completed_order"]
    ].to_dict(orient="records")

    html = f"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>TiffinBox Delivery — Unit Economics &amp; Funnel Dashboard</title>
  <style>
    :root {{ --blue:#1E3A8A; --mustard:#D97706; --green:#059669; --red:#DC2626; --bg:#FFFBEB; --card:#FFFFFF; --text:#111827; --muted:#6B7280; }}
    * {{ box-sizing:border-box; font-family: 'Segoe UI', system-ui, -apple-system, sans-serif; }}
    body {{ margin:0; background:var(--bg); color:var(--text); }}
    header {{ background:linear-gradient(135deg, #1E3A8A, #172554); color:#fff; padding:20px 28px; display:flex; flex-wrap:wrap; justify-content:space-between; align-items:center; gap:14px; border-bottom:4px solid var(--mustard); }}
    header h1 {{ margin:0; font-size:20px; }}
    header p {{ margin:4px 0 0; font-size:13px; color:#FDE68A; }}
    .filters {{ display:flex; flex-wrap:wrap; gap:10px; }}
    .filters select, .filters button {{ padding:7px 12px; border-radius:6px; border:1px solid #3B82F6; background:#0F172A; color:#F8FAFC; font-size:13px; cursor:pointer; }}
    .filters button {{ background:var(--mustard); border-color:var(--mustard); color:#111827; font-weight:700; }}
    main {{ max-width:1280px; margin:20px auto; padding:0 20px 32px; }}
    .kpis {{ display:grid; grid-template-columns:repeat(auto-fit, minmax(185px, 1fr)); gap:14px; margin-bottom:18px; }}
    .kpi {{ background:var(--card); border-radius:10px; padding:16px; box-shadow:0 1px 3px rgba(0,0,0,0.08); border-top:4px solid var(--blue); }}
    .kpi .lbl {{ font-size:12px; color:var(--muted); text-transform:uppercase; letter-spacing:0.4px; }}
    .kpi .val {{ font-size:24px; font-weight:700; margin-top:6px; }}
    .kpi .sub {{ font-size:12px; color:var(--muted); margin-top:4px; }}
    .grid {{ display:grid; grid-template-columns:repeat(auto-fit, minmax(460px, 1fr)); gap:16px; margin-bottom:18px; }}
    .card {{ background:var(--card); border-radius:10px; padding:18px; box-shadow:0 1px 3px rgba(0,0,0,0.08); }}
    .card h2 {{ margin:0 0 14px; font-size:15px; color:var(--blue); }}
    .bar-row {{ display:grid; grid-template-columns:165px 1fr 84px; align-items:center; gap:10px; margin-bottom:10px; font-size:13px; }}
    .bar-track {{ background:#FEF3C7; height:16px; border-radius:8px; overflow:hidden; }}
    .bar-fill {{ height:100%; border-radius:8px; transition:width .25s ease; }}
    table {{ width:100%; border-collapse:collapse; font-size:13px; }}
    th, td {{ padding:9px 10px; border-bottom:1px solid #E5E7EB; text-align:left; }}
    th {{ background:#FEF3C7; color:var(--blue); font-weight:700; }}
  </style>
</head>
<body>
  <header>
    <div>
      <h1>TiffinBox Delivery — Funnel, Payment &amp; Margin Analytics</h1>
      <p>Interactive Business Analyst Dashboard • Jul–Dec 2025 (Chandigarh Tricity)</p>
    </div>
    <div class="filters">
      <select id="fMonth"><option value="ALL">All Months</option></select>
      <select id="fZone"><option value="ALL">All Zones</option></select>
      <select id="fPay"><option value="ALL">All Payments</option></select>
      <button id="btnReset">Reset Filters</button>
    </div>
  </header>
  <main>
    <section class="kpis" id="kpiRow"></section>
    <section class="grid">
      <div class="card">
        <h2>Order Cancellation Rate % by Payment Method</h2>
        <div id="payChart"></div>
      </div>
      <div class="card">
        <h2>Contribution Margin % by Zone</h2>
        <div id="zoneChart"></div>
      </div>
      <div class="card">
        <h2>Contribution Margin % by Meal Plan</h2>
        <div id="planChart"></div>
      </div>
      <div class="card">
        <h2>Web Conversion Funnel (% of Visits)</h2>
        <div id="funnelChart"></div>
      </div>
    </section>
    <section class="card">
      <h2>Zone &amp; Payment Unit Economics Breakdown</h2>
      <div style="overflow-x:auto;">
        <table>
          <thead><tr><th>Zone</th><th>Orders</th><th>Delivered</th><th>Net Revenue (₹)</th><th>Delivery Cost (₹)</th><th>Contribution (₹)</th><th>Margin %</th></tr></thead>
          <tbody id="zoneTable"></tbody>
        </table>
      </div>
    </section>
  </main>
  <script>
    const ORDERS = {json.dumps(ord_records, separators=(",", ":"))};
    const FUNNEL = {json.dumps(fun_records, separators=(",", ":"))};
    const fMonth = document.getElementById('fMonth');
    const fZone = document.getElementById('fZone');
    const fPay = document.getElementById('fPay');

    function populate(el, vals) {{
      [...new Set(vals)].sort().forEach(v => {{
        const o = document.createElement('option'); o.value = v; o.textContent = v; el.appendChild(o);
      }});
    }}
    populate(fMonth, ORDERS.map(d => d.ym));
    populate(fZone, ORDERS.map(d => d.zone));
    populate(fPay, ORDERS.map(d => d.payment_method));

    function renderBars(elId, rows, colorFn, maxVal=100, suffix='%') {{
      document.getElementById(elId).innerHTML = rows.map(r => `
        <div class="bar-row">
          <div>${{r.label}}</div>
          <div class="bar-track"><div class="bar-fill" style="width:${{Math.min(100, (r.val/maxVal)*100).toFixed(1)}}%;background:${{colorFn(r.val)}}"></div></div>
          <div style="text-align:right;font-weight:700">${{r.val.toFixed(1)}}${{suffix}}</div>
        </div>
      `).join('');
    }}

    const inr = v => '₹' + Math.round(v).toLocaleString('en-IN');

    function update() {{
      const m = fMonth.value, z = fZone.value, p = fPay.value;
      const rows = ORDERS.filter(d => (m==='ALL'||d.ym===m) && (z==='ALL'||d.zone===z) && (p==='ALL'||d.payment_method===p));
      const frows = FUNNEL.filter(d => (m==='ALL'||d.ym===m) && (z==='ALL'||d.zone===z) && (p==='ALL'||d.selected_payment===p));

      const totalOrd = rows.length;
      const deliv = rows.filter(r => r.order_status === 'Delivered').length;
      const cancelPct = totalOrd ? 100 * (totalOrd - deliv) / totalOrd : 0;
      const netRev = rows.reduce((s, r) => s + r.net_revenue_inr, 0);
      const contrib = rows.reduce((s, r) => s + r.contrib, 0);
      const marginPct = netRev ? 100 * contrib / netRev : 0;
      const aov = deliv ? netRev / deliv : 0;

      document.getElementById('kpiRow').innerHTML = `
        <div class="kpi"><div class="lbl">Net Revenue</div><div class="val">${{inr(netRev)}}</div><div class="sub">${{deliv.toLocaleString()}} delivered orders</div></div>
        <div class="kpi" style="border-color:var(--green)"><div class="lbl">Contribution</div><div class="val">${{inr(contrib)}}</div><div class="sub">${{marginPct.toFixed(1)}}% margin</div></div>
        <div class="kpi" style="border-color:var(--red)"><div class="lbl">Cancellation Rate</div><div class="val">${{cancelPct.toFixed(1)}}%</div><div class="sub">${{totalOrd - deliv}} cancelled orders</div></div>
        <div class="kpi" style="border-color:var(--mustard)"><div class="lbl">Delivered AOV</div><div class="val">${{inr(aov)}}</div><div class="sub">Avg order basket</div></div>
      `;

      const payRows = ['COD', 'PhonePe', 'GPay'].map(pm => {{
        const sub = rows.filter(r => r.payment_method === pm);
        const cr = sub.length ? 100 * sub.filter(r => r.order_status==='Cancelled').length / sub.length : 0;
        return {{ label: `${{pm}} (${{sub.length}})`, val: cr }};
      }});
      renderBars('payChart', payRows, v => v > 10 ? 'var(--red)' : 'var(--green)', 25);

      const zoneRows = [...new Set(rows.map(r => r.zone))].map(zn => {{
        const sub = rows.filter(r => r.zone === zn);
        const rv = sub.reduce((s,r)=>s+r.net_revenue_inr,0);
        const cn = sub.reduce((s,r)=>s+r.contrib,0);
        return {{ label: zn, val: rv ? 100*cn/rv : 0 }};
      }}).sort((a,b)=>a.val-b.val);
      renderBars('zoneChart', zoneRows, v => v < 30 ? 'var(--red)' : (v < 34 ? 'var(--mustard)' : 'var(--green)'), 45);

      const planRows = [...new Set(rows.map(r => r.meal_plan))].map(mp => {{
        const sub = rows.filter(r => r.meal_plan === mp);
        const rv = sub.reduce((s,r)=>s+r.net_revenue_inr,0);
        const cn = sub.reduce((s,r)=>s+r.contrib,0);
        return {{ label: mp, val: rv ? 100*cn/rv : 0 }};
      }}).sort((a,b)=>b.val-a.val);
      renderBars('planChart', planRows, v => v > 36 ? 'var(--green)' : (v > 30 ? 'var(--blue)' : 'var(--mustard)'), 45);

      const visits = frows.reduce((s,r)=>s+r.visited_site,0) || 1;
      const fSteps = [
        ['1. Site Visits', frows.reduce((s,r)=>s+r.visited_site,0)],
        ['2. Menu Views', frows.reduce((s,r)=>s+r.viewed_menu,0)],
        ['3. Cart Adds', frows.reduce((s,r)=>s+r.added_to_cart,0)],
        ['4. Checkout Starts', frows.reduce((s,r)=>s+r.started_checkout,0)],
        ['5. Orders Completed', frows.reduce((s,r)=>s+r.completed_order,0)],
      ].map(([lbl, cnt]) => ({{ label: `${{lbl}} (${{cnt}})`, val: 100*cnt/visits }}));
      renderBars('funnelChart', fSteps, () => 'var(--blue)', 100);

      const tbl = [...new Set(rows.map(r => r.zone))].map(zn => {{
        const sub = rows.filter(r => r.zone === zn);
        const dl = sub.filter(r => r.order_status==='Delivered').length;
        const rv = sub.reduce((s,r)=>s+r.net_revenue_inr,0);
        const dc = sub.reduce((s,r)=>s+r.delivery_cost_inr,0);
        const cn = sub.reduce((s,r)=>s+r.contrib,0);
        return {{ zn, cnt: sub.length, dl, rv, dc, cn, m: rv ? 100*cn/rv : 0 }};
      }}).sort((a,b)=>b.m-a.m);
      document.getElementById('zoneTable').innerHTML = tbl.map(t => `
        <tr><td><strong>${{t.zn}}</strong></td><td>${{t.cnt}}</td><td>${{t.dl}}</td>
        <td>${{inr(t.rv)}}</td><td>${{inr(t.dc)}}</td><td>${{inr(t.cn)}}</td><td><strong>${{t.m.toFixed(1)}}%</strong></td></tr>
      `).join('');
    }}

    [fMonth, fZone, fPay].forEach(el => el.addEventListener('change', update));
    document.getElementById('btnReset').addEventListener('click', () => {{
      fMonth.value = 'ALL'; fZone.value = 'ALL'; fPay.value = 'ALL'; update();
    }});
    update();
  </script>
</body>
</html>"""
    out_html = OUT_DIR / "index.html"
    out_html.write_text(html, encoding="utf-8")
    print(f"Wrote {out_html}")


def main() -> None:
    orders = pd.read_csv(DATA_DIR / "orders.csv")
    funnel = pd.read_csv(DATA_DIR / "funnel_events.csv")
    build_charts_png(orders, funnel)
    build_html_dashboard(orders, funnel)


if __name__ == "__main__":
    main()
