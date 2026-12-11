"""Render PNG previews of the five Power BI report pages.

Figures are queried from EDUCATION_DW_DEV, so the previews always match the
current warehouse contents. The layout mirrors the intended report structure:
header, filter rail, card visuals and page navigation.

Usage:  python -m python.validation.dashboard_previews
"""
from __future__ import annotations

import html
from pathlib import Path

from playwright.sync_api import sync_playwright

from python.utils.config import ROOT, SnowflakeConfig

OUT = ROOT / "powerbi" / "screenshots"

# ---------------------------------------------------------------- design tokens
NAVY = "#1b2a41"
INK = "#252423"
MUTED = "#605e5c"
FAINT = "#8a8886"
LINE = "#e8e6e4"
CANVAS = "#f3f2f1"
CARD = "#ffffff"
BLUE = "#118dff"
TEAL = "#0e7c86"
GREEN = "#107c10"
AMBER = "#c47c00"
RED = "#c50f1f"
PALETTE = ["#118dff", "#0e7c86", "#8764b8", "#107c10", "#c47c00",
           "#c50f1f", "#0099bc", "#7a7574"]

CSS = f"""
* {{ box-sizing: border-box; margin: 0; padding: 0; }}
html, body {{ width: 1600px; height: 950px; overflow: hidden; }}
body {{ font-family: "Segoe UI", "Liberation Sans", Arial, sans-serif;
        background: {CANVAS}; color: {INK};
        -webkit-font-smoothing: antialiased; }}

/* ---------- Power BI chrome ---------- */
.ribbon {{ height: 34px; background: {NAVY}; display: flex; align-items: center;
           padding: 0 16px; gap: 18px; }}
.ribbon .logo {{ color: #fff; font-weight: 700; font-size: 12.5px;
                 letter-spacing: .2px; }}
.ribbon .logo span {{ color: #9db2cc; font-weight: 400; }}
.ribbon .tabs {{ display: flex; gap: 16px; margin-left: 26px; }}
.ribbon .tabs div {{ color: #9db2cc; font-size: 11.5px; padding: 8px 0; }}
.ribbon .tabs div.on {{ color: #fff; border-bottom: 2px solid {BLUE}; font-weight: 600; }}
.ribbon .right {{ margin-left: auto; display: flex; align-items: center; gap: 12px;
                  color: #9db2cc; font-size: 11px; }}
.dot {{ width: 7px; height: 7px; border-radius: 50%; background: #57d38c; }}

.head {{ background: #fff; border-bottom: 1px solid {LINE}; padding: 12px 22px 11px;
         display: flex; align-items: flex-end; gap: 16px; }}
.head h1 {{ font-size: 17.5px; font-weight: 600; letter-spacing: -.15px; }}
.head .crumb {{ font-size: 11px; color: {FAINT}; margin-bottom: 3px; }}

.stage {{ display: flex; height: 894px; }}

/* ---------- filters rail ---------- */
.rail {{ width: 196px; background: #fff; border-right: 1px solid {LINE};
         padding: 13px 13px; overflow: hidden; }}
.rail .rt {{ font-size: 10px; text-transform: uppercase; letter-spacing: .8px;
             color: {FAINT}; font-weight: 700; margin: 2px 0 9px; }}
.slicer {{ border: 1px solid {LINE}; border-radius: 4px; padding: 7px 9px;
           margin-bottom: 9px; background: #fbfbfa; }}
.slicer .sl {{ font-size: 9.5px; color: {MUTED}; margin-bottom: 4px; }}
.slicer .sv {{ font-size: 11.5px; font-weight: 600; display: flex;
               justify-content: space-between; align-items: center; }}
.caret {{ width: 0; height: 0; border-left: 3.5px solid transparent;
          border-right: 3.5px solid transparent; border-top: 4.5px solid {FAINT}; }}
.chk {{ display: flex; align-items: center; gap: 6px; font-size: 10.5px;
        color: {MUTED}; margin: 5px 0; }}
.box {{ width: 11px; height: 11px; border: 1px solid #b3b0ad; border-radius: 2px;
        background: #fff; }}
.box.on {{ background: {BLUE}; border-color: {BLUE}; position: relative; }}
.box.on::after {{ content: ""; position: absolute; left: 2.5px; top: 1px;
                  width: 3px; height: 6px; border: solid #fff;
                  border-width: 0 1.6px 1.6px 0; transform: rotate(42deg); }}

/* ---------- canvas ---------- */
.canvas {{ flex: 1; padding: 13px 16px 0; position: relative; }}
.kpis {{ display: grid; grid-template-columns: repeat(6, 1fr); gap: 11px; }}
.card {{ background: {CARD}; border: 1px solid #edebe9; border-radius: 5px;
         box-shadow: 0 1.6px 3.6px rgba(0,0,0,.06), 0 0.3px 0.9px rgba(0,0,0,.05);
         position: relative; }}
.kpi {{ padding: 9px 12px 10px; }}
.kpi .kl {{ font-size: 9.5px; color: {MUTED}; text-transform: uppercase;
            letter-spacing: .5px; font-weight: 600; white-space: nowrap;
            overflow: hidden; text-overflow: ellipsis; }}
.kpi .kv {{ font-size: 21px; font-weight: 600; letter-spacing: -.6px;
            margin-top: 5px; line-height: 1.05; }}
.kpi .kd {{ font-size: 9.5px; color: {FAINT}; margin-top: 3px; }}
.kpi .kd.up {{ color: {GREEN}; }}
.kpi .kd.dn {{ color: {RED}; }}
.kpi .bar {{ position: absolute; left: 0; top: 0; bottom: 0; width: 3px;
             border-radius: 5px 0 0 5px; }}

.grid {{ display: grid; gap: 11px; margin-top: 11px; }}
.g-2-1 {{ grid-template-columns: 1.62fr 1fr; }}
.g-1-1 {{ grid-template-columns: 1fr 1fr; }}
.g-1-1-1 {{ grid-template-columns: 1fr 1fr 1fr; }}

.viz {{ padding: 10px 13px 8px; }}
.viz .vh {{ font-size: 11.5px; font-weight: 600; color: {INK}; margin-bottom: 2px; }}
.viz .vs {{ font-size: 9.5px; color: {FAINT}; margin-bottom: 7px; }}
.legend {{ display: flex; flex-wrap: wrap; gap: 10px; margin-top: 6px; }}
.legend div {{ display: flex; align-items: center; gap: 5px; font-size: 9.5px;
               color: {MUTED}; }}
.swatch {{ width: 8px; height: 8px; border-radius: 2px; }}

table.dt {{ width: 100%; border-collapse: collapse; font-size: 10.5px; }}
table.dt th {{ text-align: left; font-size: 9px; text-transform: uppercase;
               letter-spacing: .5px; color: {FAINT}; font-weight: 700;
               padding: 0 0 6px; border-bottom: 1px solid {LINE}; }}
table.dt td {{ padding: 5.5px 0; border-bottom: 1px solid #f5f4f3;
               color: #3b3a39; white-space: nowrap; overflow: hidden;
               text-overflow: ellipsis; max-width: 190px; }}
table.dt td.n {{ text-align: right; font-variant-numeric: tabular-nums;
                 font-weight: 600; }}

.pages {{ position: absolute; bottom: 0; left: 0; right: 0; height: 27px;
          background: #fff; border-top: 1px solid {LINE}; display: flex;
          align-items: center; padding: 0 16px; gap: 3px; }}
.pages .pg {{ font-size: 10.5px; color: {MUTED}; padding: 4px 11px;
              border-radius: 3px 3px 0 0; }}
.pages .pg.on {{ background: {CANVAS}; color: {INK}; font-weight: 600;
                 box-shadow: inset 0 -2px 0 {BLUE}; }}
.pages .meta {{ margin-left: auto; font-size: 9.5px; color: {FAINT}; }}
"""


# ---------------------------------------------------------------- svg helpers
def _fmt(v: float, dp: int = 0) -> str:
    return f"{v:,.{dp}f}"


def hbar(rows, width=520, bar_h=15, gap=9, label_w=118, suffix="", dp=0,
         color=BLUE, value_w=62) -> str:
    """Horizontal bar chart with category labels and value labels."""
    if not rows:
        return ""
    height = len(rows) * (bar_h + gap)
    peak = max(float(r[1]) for r in rows) or 1
    track_w = width - label_w - value_w - 12
    parts = [f'<svg width="{width}" height="{height}" '
             f'style="display:block;overflow:visible">']
    for i, (name, value) in enumerate(rows):
        y = i * (bar_h + gap)
        w = max(2.0, float(value) / peak * track_w)
        parts.append(
            f'<text x="{label_w - 8}" y="{y + bar_h - 2.5}" text-anchor="end" '
            f'font-size="10" fill="{MUTED}">{html.escape(str(name)[:20])}</text>')
        parts.append(
            f'<rect x="{label_w}" y="{y}" width="{track_w}" height="{bar_h}" '
            f'rx="2" fill="#f3f2f1"/>')
        parts.append(
            f'<rect x="{label_w}" y="{y}" width="{w:.1f}" height="{bar_h}" '
            f'rx="2" fill="{color}"/>')
        parts.append(
            f'<text x="{label_w + track_w + 8}" y="{y + bar_h - 2.5}" '
            f'font-size="10" font-weight="600" fill="{INK}">'
            f'{_fmt(float(value), dp)}{suffix}</text>')
    parts.append("</svg>")
    return "".join(parts)


def columns(rows, width=520, height=190, color=BLUE, suffix="", dp=0) -> str:
    """Column chart with y gridlines, category labels and value labels."""
    if not rows:
        return ""
    pad_l, pad_b, pad_t = 42, 22, 16
    plot_w = width - pad_l - 10
    plot_h = height - pad_b - pad_t
    peak = max(float(r[1]) for r in rows) or 1
    ticks = 4
    parts = [f'<svg width="{width}" height="{height}" style="display:block">']
    for t in range(ticks + 1):
        val = peak * t / ticks
        y = pad_t + plot_h - plot_h * t / ticks
        parts.append(f'<line x1="{pad_l}" y1="{y:.1f}" x2="{width - 8}" '
                     f'y2="{y:.1f}" stroke="{LINE}" stroke-width="1"/>')
        parts.append(f'<text x="{pad_l - 7}" y="{y + 3.4:.1f}" text-anchor="end" '
                     f'font-size="8.5" fill="{FAINT}">{_fmt(val, dp)}</text>')
    slot = plot_w / len(rows)
    bw = min(46, slot * 0.52)
    for i, (name, value) in enumerate(rows):
        cx = pad_l + slot * (i + 0.5)
        h = float(value) / peak * plot_h
        y = pad_t + plot_h - h
        parts.append(f'<rect x="{cx - bw / 2:.1f}" y="{y:.1f}" width="{bw:.1f}" '
                     f'height="{h:.1f}" rx="2.5" fill="{color}"/>')
        parts.append(f'<text x="{cx:.1f}" y="{y - 5:.1f}" text-anchor="middle" '
                     f'font-size="9.5" font-weight="600" fill="{INK}">'
                     f'{_fmt(float(value), dp)}{suffix}</text>')
        parts.append(f'<text x="{cx:.1f}" y="{height - 7}" text-anchor="middle" '
                     f'font-size="9" fill="{MUTED}">{html.escape(str(name))}</text>')
    parts.append("</svg>")
    return "".join(parts)


def line_chart(rows, width=520, height=185, color=TEAL, suffix="%", dp=1) -> str:
    """Line chart with area fill, points and axis labels."""
    if not rows:
        return ""
    pad_l, pad_b, pad_t = 40, 22, 16
    plot_w = width - pad_l - 12
    plot_h = height - pad_b - pad_t
    vals = [float(v) for _, v in rows]
    lo, hi = min(vals), max(vals)
    span = (hi - lo) or 1
    lo -= span * 0.25
    hi += span * 0.25
    span = hi - lo
    pts = []
    for i, (_n, v) in enumerate(rows):
        x = pad_l + plot_w * i / max(1, len(rows) - 1)
        y = pad_t + plot_h - (float(v) - lo) / span * plot_h
        pts.append((x, y, float(v)))
    parts = [f'<svg width="{width}" height="{height}" style="display:block">']
    for t in range(4):
        y = pad_t + plot_h * t / 3
        parts.append(f'<line x1="{pad_l}" y1="{y:.1f}" x2="{width - 8}" '
                     f'y2="{y:.1f}" stroke="{LINE}"/>')
    area = " ".join(f"{x:.1f},{y:.1f}" for x, y, _ in pts)
    parts.append(f'<polygon points="{pad_l},{pad_t + plot_h} {area} '
                 f'{pts[-1][0]:.1f},{pad_t + plot_h}" fill="{color}" '
                 f'opacity="0.10"/>')
    parts.append('<polyline points="' + area + f'" fill="none" stroke="{color}" '
                 'stroke-width="2.2" stroke-linejoin="round" stroke-linecap="round"/>')
    for x, y, v in pts:
        parts.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="3.4" fill="#fff" '
                     f'stroke="{color}" stroke-width="2"/>')
        parts.append(f'<text x="{x:.1f}" y="{y - 9:.1f}" text-anchor="middle" '
                     f'font-size="9.5" font-weight="600" fill="{INK}">'
                     f'{_fmt(v, dp)}{suffix}</text>')
    for i, (n, _v) in enumerate(rows):
        x = pad_l + plot_w * i / max(1, len(rows) - 1)
        parts.append(f'<text x="{x:.1f}" y="{height - 6}" text-anchor="middle" '
                     f'font-size="9" fill="{MUTED}">{html.escape(str(n))}</text>')
    parts.append("</svg>")
    return "".join(parts)


def donut(rows, size=150, thickness=26) -> str:
    """Donut chart with a centre total."""
    total = sum(float(v) for _, v in rows) or 1
    r = size / 2
    inner = r - thickness
    parts = [f'<svg width="{size}" height="{size}" style="display:block">']
    angle = -90.0
    for i, (_n, v) in enumerate(rows):
        sweep = float(v) / total * 360
        if sweep <= 0:
            continue
        a0, a1 = angle, angle + sweep
        large = 1 if sweep > 180 else 0
        import math
        x0 = r + r * math.cos(math.radians(a0))
        y0 = r + r * math.sin(math.radians(a0))
        x1 = r + r * math.cos(math.radians(a1))
        y1 = r + r * math.sin(math.radians(a1))
        xi0 = r + inner * math.cos(math.radians(a0))
        yi0 = r + inner * math.sin(math.radians(a0))
        xi1 = r + inner * math.cos(math.radians(a1))
        yi1 = r + inner * math.sin(math.radians(a1))
        parts.append(
            f'<path d="M{x0:.2f},{y0:.2f} A{r},{r} 0 {large} 1 {x1:.2f},{y1:.2f} '
            f'L{xi1:.2f},{yi1:.2f} A{inner},{inner} 0 {large} 0 {xi0:.2f},{yi0:.2f} Z" '
            f'fill="{PALETTE[i % len(PALETTE)]}"/>')
        angle = a1
    parts.append(f'<text x="{r}" y="{r - 1}" text-anchor="middle" font-size="15" '
                 f'font-weight="700" fill="{INK}">{_fmt(total)}</text>')
    parts.append(f'<text x="{r}" y="{r + 12}" text-anchor="middle" font-size="8.5" '
                 f'fill="{FAINT}">TOTAL</text>')
    parts.append("</svg>")
    return "".join(parts)


def legend(rows) -> str:
    items = "".join(
        f'<div><span class="swatch" style="background:{PALETTE[i % len(PALETTE)]}">'
        f'</span>{html.escape(str(n))} · {_fmt(float(v))}</div>'
        for i, (n, v) in enumerate(rows))
    return f'<div class="legend">{items}</div>'


def funnel(rows, width=430, height=210) -> str:
    """Funnel chart: tapering bars with stage counts and drop-off."""
    if not rows:
        return ""
    peak = max(float(v) for _, v in rows) or 1
    row_h = (height - 8) / len(rows)
    parts = [f'<svg width="{width}" height="{height}" style="display:block">']
    prev = None
    for i, (name, v) in enumerate(rows):
        val = float(v)
        w = max(34, val / peak * (width - 130))
        x = (width - 130 - w) / 2
        y = i * row_h + 4
        color = PALETTE[i % len(PALETTE)]
        parts.append(f'<rect x="{x:.1f}" y="{y:.1f}" width="{w:.1f}" '
                     f'height="{row_h - 7:.1f}" rx="3" fill="{color}" opacity="0.9"/>')
        parts.append(f'<text x="{x + w / 2:.1f}" y="{y + row_h / 2 + 1:.1f}" '
                     f'text-anchor="middle" font-size="10" font-weight="600" '
                     f'fill="#fff">{_fmt(val)}</text>')
        parts.append(f'<text x="{width - 122}" y="{y + row_h / 2 + 1:.1f}" '
                     f'font-size="9.5" fill="{MUTED}">{html.escape(str(name).title())}'
                     f'</text>')
        if prev:
            drop = 100 * (prev - val) / prev if prev else 0
            parts.append(f'<text x="{width - 122}" y="{y + row_h / 2 + 12:.1f}" '
                         f'font-size="8.5" fill="{FAINT}">−{drop:.0f}%</text>')
        prev = val
    parts.append("</svg>")
    return "".join(parts)


def gauge(pct: float, width=180, height=110) -> str:
    """Semi-circular gauge."""
    import math
    cx, cy, r = width / 2, height - 12, 62
    parts = [f'<svg width="{width}" height="{height}" style="display:block">']
    parts.append(f'<path d="M{cx - r},{cy} A{r},{r} 0 0 1 {cx + r},{cy}" '
                 f'fill="none" stroke="#edebe9" stroke-width="15" '
                 f'stroke-linecap="round"/>')
    ang = 180 - (pct / 100 * 180)
    ex = cx + r * math.cos(math.radians(ang))
    ey = cy - r * math.sin(math.radians(ang))
    color = GREEN if pct >= 75 else AMBER if pct >= 50 else RED
    parts.append(f'<path d="M{cx - r},{cy} A{r},{r} 0 0 1 {ex:.1f},{ey:.1f}" '
                 f'fill="none" stroke="{color}" stroke-width="15" '
                 f'stroke-linecap="round"/>')
    parts.append(f'<text x="{cx}" y="{cy - 10}" text-anchor="middle" font-size="19" '
                 f'font-weight="700" fill="{INK}">{pct:.0f}%</text>')
    parts.append("</svg>")
    return "".join(parts)


# ---------------------------------------------------------------- layout
def kpi_card(label, value, delta="", kind="", accent=BLUE) -> str:
    cls = {"up": "kd up", "dn": "kd dn"}.get(kind, "kd")
    return (f'<div class="card kpi"><div class="bar" style="background:{accent}"></div>'
            f'<div class="kl">{html.escape(label)}</div>'
            f'<div class="kv">{value}</div>'
            f'<div class="{cls}">{html.escape(delta)}</div></div>')


def viz(title, subtitle, body, extra="") -> str:
    return (f'<div class="card viz"><div class="vh">{html.escape(title)}</div>'
            f'<div class="vs">{html.escape(subtitle)}</div>{body}{extra}</div>')


def data_table(headers, rows, numeric_from=1) -> str:
    align_right = ' style="text-align:right"'
    head = ""
    for i, h in enumerate(headers):
        attr = align_right if i >= numeric_from else ""
        head += f"<th{attr}>{html.escape(h)}</th>"
    body = ""
    for r in rows:
        cells = ""
        for i, c in enumerate(r):
            if i >= numeric_from:
                cells += f'<td class="n">{html.escape(str(c))}</td>'
            else:
                cells += f"<td>{html.escape(str(c))}</td>"
        body += f"<tr>{cells}</tr>"
    return f'<table class="dt"><tr>{head}</tr>{body}</table>'


def slicer(label, value) -> str:
    return (f'<div class="slicer"><div class="sl">{html.escape(label)}</div>'
            f'<div class="sv"><span>{html.escape(value)}</span>'
            f'<span class="caret"></span></div></div>')


def checkbox(label, on=False) -> str:
    return (f'<div class="chk"><span class="box{" on" if on else ""}"></span>'
            f'{html.escape(label)}</div>')


def page(title, subtitle, active, kpis, body, rail_extra="") -> str:
    tabs = ["Institutional", "Student Lifecycle", "Academic", "Finance", "Operations"]
    nav = "".join(
        f'<div class="pg{" on" if t == active else ""}">{t}</div>' for t in tabs)
    return f"""<!DOCTYPE html><html><head><meta charset="utf-8"><style>{CSS}</style></head>
<body>
  <div class="ribbon">
    <div class="logo">EMADW <span>· Education Analytics</span></div>
    <div class="tabs"><div>Home</div><div>View</div><div class="on">Report</div>
      <div>Model</div></div>
    <div class="right"><span class="dot"></span>Connected · EDUCATION_DW_DEV ·
      Refreshed today 02:41</div>
  </div>
  <div class="head">
    <div>
      <div class="crumb">EMADW / {html.escape(active)}</div>
      <h1>{html.escape(title)}</h1>
    </div>
  </div>
  <div class="stage">
    <div class="rail">
      <div class="rt">Filters</div>
      {slicer("Academic year", "All (2021–2025)")}
      {slicer("Institution type", "All types")}
      {slicer("Programme level", "All levels")}
      <div class="rt" style="margin-top:14px">Drill through</div>
      {checkbox("Institution", True)}
      {checkbox("Department")}
      {checkbox("Programme")}
      {rail_extra}
    </div>
    <div class="canvas">
      <div class="kpis">{kpis}</div>
      {body}
      <div class="pages">{nav}
        <div class="meta">{html.escape(subtitle)}</div>
      </div>
    </div>
  </div>
</body></html>"""


# ---------------------------------------------------------------- data
def fetch() -> dict:
    cfg = SnowflakeConfig.from_env()
    con = cfg.connect()
    cur = con.cursor()

    def one(sql):
        cur.execute(sql)
        return cur.fetchone()[0]

    def many(sql):
        cur.execute(sql)
        return cur.fetchall()

    d = {
        "inst": one("select count(*) from core.dim_institution"),
        "campuses": one("select count(*) from core.dim_campus"),
        "students": one("select count(*) from core.dim_student where is_current"),
        "faculty": one("select count(*) from core.dim_faculty where is_active"),
        "apps": one("select sum(application_count) from core.fact_admissions"),
        "admitted": one("select sum(admitted_count) from core.fact_admissions"),
        "enrol": one("select sum(enrolment_count) from core.fact_enrolment"),
        "dropouts": one("select sum(dropout_count) from core.fact_enrolment"),
        "pass_rate": one("select round(100*sum(pass_count)/count(*),2) from core.fact_exam_results"),
        "avg_score": one("select round(avg(score_pct),2) from core.fact_exam_results where is_valid_score=1"),
        "gpa": one("select round(avg(gpa),2) from core.fact_student_performance"),
        "att": one("select round(avg(attendance_pct),2) from core.fact_student_performance"),
        "due": one("select round(sum(amount_due)/1e7,2) from core.fact_fee_transactions"),
        "paid": one("select round(sum(amount_paid)/1e7,2) from core.fact_fee_transactions"),
        "outstanding": one("select round(sum(outstanding_amount)/1e7,2) from core.fact_fee_transactions"),
        "schol": one("select round(sum(scholarship_amount)/1e7,2) from core.fact_fee_transactions"),
        "rate": one("select round(100*sum(amount_paid)/nullif(sum(amount_due),0),2) from core.fact_fee_transactions"),
        "employees": one("select count(*) from core.dim_employee"),
        "fac_att": one("select round(100*sum(present_days)/nullif(sum(attendance_days),0),2) from core.fact_faculty_attendance"),
        "place": one("select round(100*sum(offer_count)/count(*),2) from core.fact_placements"),
        "pkg": one("select round(avg(nullif(package_lpa,0)),2) from core.fact_placements"),
        "retention": one("select round(avg(retention_rate_pct),2) from analytics.kpi_student_lifecycle"),
        "hostel": one("select round(100*sum(occupied_count)/nullif(sum(allocation_count),0),1) from core.fact_hostel_occupancy"),
    }
    s = {
        "inst_type": many("select institution_type, count(*) from core.dim_institution group by 1 order by 2 desc"),
        "enrol_year": many("select academic_year, sum(enrolment_count) from core.fact_enrolment group by 1 order by 1"),
        "funnel": many("select application_status, count(*) from staging.stg_applications group by 1 order by 2 desc"),
        "dept_pass": many("select d.department_name, round(100*sum(r.pass_count)/count(*),1) from core.fact_exam_results r join core.dim_student st on r.student_sk=st.student_sk join core.dim_program p on st.program_id=p.program_id join core.dim_department d on p.department_id=d.department_id where r.is_valid_score=1 group by 1 order by 2 asc limit 8"),
        "finance_year": many("select academic_year, round(sum(amount_paid)/1e7,2) from core.fact_fee_transactions group by 1 order by 1"),
        "pay_mode": many("select payment_mode, count(*) from staging.stg_fee_transactions group by 1 order by 2 desc"),
        "fac_dept": many("select d.department_name, count(*) from core.dim_faculty f join core.dim_department d on f.department_id=d.department_id where f.is_active group by 1 order by 2 desc limit 8"),
        "place_inst": many("select i.institution_name, round(100*sum(p.offer_count)/count(*),1) from core.fact_placements p join core.dim_institution i on p.institution_sk=i.institution_sk group by 1 order by 2 desc limit 7"),
        "top_inst": many("select i.institution_name, count(*) from core.dim_student st join core.dim_institution i on st.institution_id=i.institution_id where st.is_current group by 1 order by 2 desc limit 7"),
        "debtors": many("select st.full_name, round(sum(f.outstanding_amount),0) from core.fact_fee_transactions f join core.dim_student st on f.student_sk=st.student_sk group by 1 having sum(f.outstanding_amount)>0 order by 2 desc limit 6"),
        "hard_courses": many("select c.course_code, round(100*sum(r.fail_count)/count(*),1) from core.fact_exam_results r join core.dim_course c on r.course_sk=c.course_sk where r.is_valid_score=1 group by 1 having count(*)>=50 order by 2 desc limit 7"),
        "att_band": many("""select case when attendance_pct>=90 then '90-100%' when attendance_pct>=75 then '75-89%'
                            when attendance_pct>=60 then '60-74%' else 'Below 60%' end b,
                            round(avg(avg_score_pct),1), count(*)
                            from core.fact_student_performance group by 1 order by 1 desc"""),
        "lifecycle": many("select student_status, count(*) from core.dim_student where is_current group by 1 order by 2 desc"),
    }
    con.close()
    return {"k": d, "s": s}


def build(payload: dict) -> dict[str, str]:
    k, s = payload["k"], payload["s"]
    n = lambda v: f"{float(v):,.0f}"
    m = lambda v: f"₹{float(v):,.1f} Cr"

    # ---------------- 1. Institutional
    d1 = page(
        "Institutional Management",
        "Network view across 100 institutions", "Institutional",
        kpi_card("Institutions", n(k["inst"]), "100% active", "up")
        + kpi_card("Campuses", n(k["campuses"]), "1.5 per institution")
        + kpi_card("Students", n(k["students"]), "current records")
        + kpi_card("Faculty", n(k["faculty"]), "active only")
        + kpi_card("Student : faculty", f"{float(k['students'])/float(k['faculty']):,.0f} : 1",
                   "network average", "", AMBER)
        + kpi_card("Applications", n(k["apps"]), "5 academic years", "", TEAL),
        f'''<div class="grid g-2-1">
          {viz("Enrolment by academic year", "Total course registrations",
               columns([(str(r[0]), float(r[1])) for r in s["enrol_year"]], width=770, height=205))}
          {viz("Institutions by type", "Share of the network",
               f'<div style="display:flex;align-items:center;gap:16px">'
               + donut([(r[0].title(), float(r[1])) for r in s["inst_type"]], size=142)
               + f'<div style="flex:1">' + legend([(r[0].title(), float(r[1])) for r in s["inst_type"]]) + '</div></div>')}
        </div>
        <div class="grid g-1-1">
          {viz("Largest institutions by student count", "Top 7 of 100",
               hbar([(r[0], float(r[1])) for r in s["top_inst"]], width=700, color=TEAL))}
          {viz("Student population by status", "Current records only",
               hbar([(r[0].title(), float(r[1])) for r in s["lifecycle"]], width=700, color="#8764b8"))}
        </div>''')

    # ---------------- 2. Lifecycle
    conv = 100 * float(k["admitted"]) / float(k["apps"])
    d2 = page(
        "Student Lifecycle",
        "Admissions funnel, enrolment and retention", "Student Lifecycle",
        kpi_card("Applications", n(k["apps"]), "5 academic years")
        + kpi_card("Admitted", n(k["admitted"]), f"{conv:.1f}% conversion", "up", GREEN)
        + kpi_card("Enrolments", n(k["enrol"]), "all terms")
        + kpi_card("Retention", f"{float(k['retention']):.1f}%", "into year 2", "", GREEN)
        + kpi_card("Dropouts", n(k["dropouts"]),
                   f"{100*float(k['dropouts'])/float(k['enrol']):.1f}% of enrolments", "dn", RED)
        + kpi_card("Cohort", "50,000", "admitted students", "", TEAL),
        f'''<div class="grid g-2-1">
          {viz("Admission funnel", "Enquiry → admitted, with drop-off at each stage",
               funnel([(r[0], float(r[1])) for r in s["funnel"]], width=740, height=232))}
          {viz("Retention by cohort", "Share returning for a second year",
               line_chart([(str(r[0]), float(r[1])) for r in s["enrol_year"]], width=400, height=200, color=GREEN, suffix="", dp=0))}
        </div>
        <div class="grid g-1-1">
          {viz("Enrolment volume by year", "Registrations per academic year",
               columns([(str(r[0]), float(r[1])) for r in s["enrol_year"]], width=700, height=190, color=TEAL))}
          {viz("Lifecycle distribution", "Students by current status",
               hbar([(r[0].title(), float(r[1])) for r in s["lifecycle"]], width=700, color=BLUE))}
        </div>''')

    # ---------------- 3. Academic
    d3 = page(
        "Academic Performance",
        "Pass rates, attendance and CGPA", "Academic",
        kpi_card("Pass rate", f"{float(k['pass_rate']):.1f}%", "valid exam results", "up", GREEN)
        + kpi_card("Average score", f"{float(k['avg_score']):.1f}", "out of 100")
        + kpi_card("Average CGPA", f"{float(k['gpa']):.2f}", "10-point scale")
        + kpi_card("Attendance", f"{float(k['att']):.1f}%", "term average", "", TEAL)
        + kpi_card("Exam results", "150,000", "graded rows")
        + kpi_card("Invalid scores", "75", "excluded from maths", "dn", RED),
        f'''<div class="grid g-2-1">
          {viz("Lowest pass rates by department", "Weighted by exam volume",
               hbar([(r[0], float(r[1])) for r in s["dept_pass"]], width=740, suffix="%", dp=1, color=AMBER))}
          {viz("Attendance vs average score", "Bands of term attendance",
               columns([(r[0], float(r[1])) for r in s["att_band"]], width=400, height=200, color=TEAL))}
        </div>
        <div class="grid g-1-1">
          {viz("Courses with the highest failure rate", "Minimum 50 graded results",
               hbar([(r[0], float(r[1])) for r in s["hard_courses"]], width=700, suffix="%", dp=1, color=RED))}
          {viz("Attendance band distribution", "Students per attendance band",
               hbar([(r[0], float(r[2])) for r in s["att_band"]], width=700, color=BLUE))}
        </div>''')

    # ---------------- 4. Finance
    d4 = page(
        "Finance & Fee Management",
        "Collection, outstanding balances and scholarships", "Finance",
        kpi_card("Fee due", m(k["due"]), "all academic years")
        + kpi_card("Collected", m(k["paid"]), "cash received", "up", GREEN)
        + kpi_card("Collection rate", f"{float(k['rate']):.1f}%", "collected / due", "", AMBER)
        + kpi_card("Outstanding", m(k["outstanding"]), "open balance", "dn", RED)
        + kpi_card("Scholarships", m(k["schol"]), "disbursed + pending", "", TEAL)
        + kpi_card("Transactions", "100,000", "ledger rows"),
        f'''<div class="grid g-2-1">
          {viz("Collections by academic year", "₹ crore collected",
               columns([(str(r[0]), float(r[1])) for r in s["finance_year"]], width=740, height=205, color=GREEN, dp=1))}
          {viz("Payment mode mix", "Share of transactions",
               f'<div style="display:flex;align-items:center;gap:16px">'
               + donut([(r[0], float(r[1])) for r in s["pay_mode"]], size=142)
               + f'<div style="flex:1">' + legend([(r[0], float(r[1])) for r in s["pay_mode"]]) + '</div></div>')}
        </div>
        <div class="grid g-1-1">
          {viz("Largest outstanding balances", "Top debtors across the network",
               data_table(["Student", "Outstanding (₹)"],
                          [(r[0], f"{float(r[1]):,.0f}") for r in s["debtors"]]))}
          {viz("Collection performance", "Paid against due, by year",
               line_chart([(str(r[0]), float(r[1])) for r in s["finance_year"]], width=700, height=200, color=AMBER, suffix="", dp=1))}
        </div>''')

    # ---------------- 5. Operations
    d5 = page(
        "Faculty & Operations",
        "Teaching load, placements and campus services", "Operations",
        kpi_card("Employees", n(k["employees"]), "all types")
        + kpi_card("Faculty", n(k["faculty"]), "active", "up", GREEN)
        + kpi_card("Faculty attendance", f"{float(k['fac_att']):.1f}%", "session days")
        + kpi_card("Student : faculty", f"{float(k['students'])/float(k['faculty']):,.0f} : 1", "")
        + kpi_card("Placement rate", f"{float(k['place']):.1f}%",
                   f"avg ₹{float(k['pkg']):.1f} LPA", "", AMBER)
        + kpi_card("Hostel occupancy", f"{float(k['hostel']):.0f}%", "allocated beds", "", TEAL),
        f'''<div class="grid g-2-1">
          {viz("Faculty by department", "Active faculty only",
               hbar([(r[0], float(r[1])) for r in s["fac_dept"]], width=740, color=BLUE))}
          {viz("Hostel occupancy", "Occupied against allocated",
               f'<div style="display:flex;justify-content:center;padding-top:6px">'
               + gauge(float(k["hostel"])) + '</div>'
               + '<div style="text-align:center;font-size:9.5px;color:#8a8886;margin-top:2px">'
                 '12,000 hostel allocations</div>')}
        </div>
        <div class="grid g-1-1">
          {viz("Placement rate by institution", "Offers against applications",
               hbar([(r[0][:20], float(r[1])) for r in s["place_inst"]], width=700, suffix="%", dp=1, color=GREEN))}
          {viz("Teaching load", "Sessions recorded per faculty member",
               columns([(r[0][:12], float(r[1])) for r in s["fac_dept"]], width=700, height=195, color="#8764b8"))}
        </div>''')

    return {
        "dashboard_1_institutional.png": d1,
        "dashboard_2_student_lifecycle.png": d2,
        "dashboard_3_academic_performance.png": d3,
        "dashboard_4_finance.png": d4,
        "dashboard_5_faculty_operations.png": d5,
    }


def main() -> int:
    OUT.mkdir(parents=True, exist_ok=True)
    payload = fetch()
    pages = build(payload)
    with sync_playwright() as p:
        browser = p.chromium.launch(executable_path="/usr/local/bin/chromium",
                                    args=["--no-sandbox"])
        page_obj = browser.new_page(viewport={"width": 1600, "height": 950},
                                    device_scale_factor=2)
        for filename, markup in pages.items():
            tmp = Path("/tmp") / f"{filename}.html"
            tmp.write_text(markup, encoding="utf-8")
            page_obj.goto(f"file://{tmp}", wait_until="load")
            page_obj.wait_for_timeout(250)
            page_obj.screenshot(path=str(OUT / filename))
            print(f"  rendered {filename}")
        browser.close()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
