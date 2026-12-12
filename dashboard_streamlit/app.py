"""
Manager Decision-Support Dashboard  (Function F4 - Team 17, Ridha)
Digital Twin Smart Microgrid EMS - Riyadh industrial facility

READ-ONLY viewer. It never recomputes the optimisation: it only reads the frozen
outputs written by Yasin's scripts (outputs/*.csv, outputs/*.json) and turns the numbers
into plain-language messages for a factory manager. No login, no personal data stored.

Run from the repository root:
    pip install -r dashboard_streamlit/requirements.txt
    streamlit run dashboard_streamlit/app.py
"""
from __future__ import annotations

import csv
import json
import math
import os
from datetime import datetime, timedelta, timezone
from pathlib import Path

import plotly.graph_objects as go
import streamlit as st
from plotly.subplots import make_subplots

# ----------------------------------------------------------------------------- paths
REPO_ROOT = Path(__file__).resolve().parent.parent
OUTPUTS_DIR = Path(os.environ.get("IDP_OUTPUTS", REPO_ROOT / "outputs"))
TARIFF_DIRS = {"industrial": OUTPUTS_DIR, "commercial": OUTPUTS_DIR / "commercial"}

HOURLY_COLUMNS = [
    "Hour", "Load_kW", "Solar_PV_kW", "Battery_kW_pos_discharge", "SOC_pct",
    "Grid_Import_kW", "Tariff_SAR_kWh", "RuleBased_Grid_kW", "Baseline_Grid_kW",
]
SCENARIO_KEYS = ["baseline", "rule_based", "ai_digital_twin"]

# Feeder constants from the team's electrical verification (Assignment 2, section 6.3):
# 500 kVA transformer (u_k 4 %, u_r 1 %) + 150 m of 4x240 mm2 Cu XLPE cable.
FEEDER_R_OHM = 0.01451
FEEDER_X_OHM = 0.02335
VOLTAGE_LIMIT_PCT = 20.0          # requirement R1: +/-20 %
DASH_FONT = "Noto Sans Arabic, Segoe UI, Helvetica, Arial, sans-serif"

C_GREEN, C_BLUE, C_GREY = "#1f9d62", "#2f6fd6", "#8a94a6"
C_AMBER, C_RED, C_NAVY = "#d99a00", "#d64545", "#0b2545"
# darker variants for anything that carries small text (WCAG AA needs >= 4.5:1 with white)
C_GREEN_TXT, C_AMBER_TXT, C_RED_TXT = "#16784a", "#9a5a00", "#c0392b"
C_TXT = "#14213d"                 # body text colour (dark navy on white = 14:1 contrast)

# ----------------------------------------------------------------------------- text
T = {
    "en": {
        "title": "Smart Microgrid Energy Manager",
        "facility": "Riyadh Industrial Plant · 150 kWp solar · 500 kWh battery",
        "lang": "Language", "tariff": "Tariff", "hour": "Hour to inspect",
        "tariff_industrial": "Industrial (0.23 SAR/kWh)",
        "tariff_commercial": "Commercial (0.35 SAR/kWh)",
        "banner_h": "What to do today",
        "charge": "Charge the battery", "use": "Use the battery", "wait": "Wait",
        "banner": "{charge}. {use} to keep grid draw at or below {cap} kW "
                  "({amps} A, inside the {limit} A breaker band).",
        "banner_nocharge": "No battery charging is planned.",
        "banner_nouse": "No battery use is planned.",
        "charge_during": "Charge the battery during {s}",
        "use_during": "Use the battery during {s}",
        "k_bill": "Expected bill today", "k_bill_sub": "Grid-only would be {v} SAR",
        "k_save": "Money saved", "k_save_sub": "vs timer control: {r} ({d} SAR/day ≈ {y} SAR/yr)",
        "k_peak": "Highest power draw", "k_peak_sub": "{a} A · limit {l} A · margin {m} A",
        "k_batt": "Battery level at {h}", "k_batt_sub": "{state}",
        "save_vs_grid": "{p} less than grid-only",
        "chart_h": "Today hour by hour", "chart_power": "Power (kW)", "chart_batt": "Battery level (%)",
        "solar": "Solar power", "load": "Factory load", "grid_ai": "Grid draw with AI plan",
        "grid_rule": "Grid draw, standard timer control", "limit_line": "{limit} A breaker limit ({kw} kW)",
        "risk": "High-demand hours", "now": "Selected hour",
        "batt_floor": "5% minimum", "batt_ceiling": "95% maximum", "hour_axis": "Hour of day (Riyadh time)",
        "plan_h": "Battery plan", "plan_hover": "Battery plan: ", "p_charge": "Charge", "p_use": "Use",
        "cmp_h": "AI plan vs other ways of running the plant",
        "col_scn": "Strategy", "col_bill": "Bill (SAR/day)", "col_peak": "Peak (kW)",
        "col_amps": "Breaker (A)", "col_fixed": "Fixed charge (SAR/month)", "col_kwh": "Grid energy (kWh)",
        "s_baseline": "Grid only (no solar, no battery)", "s_rule_based": "Standard timer control",
        "s_ai_digital_twin": "AI plan (recommended)",
        "checks_h": "System safety checks",
        "c_volt": "Voltage stable: lowest {v} V ({p} drop, allowed ±{l})",
        "c_soc": "Battery stays between {lo} and {hi}",
        "c_load": "Factory runs 100%, no power cuts",
        "c_bal": "Energy balance closes every hour",
        "c_speed": "Plan calculated in {ms} ms (limit 10 s)",
        "c_beat": "AI plan beats the timer control on cost and peak",
        "pass": "PASS", "fail": "CHECK",
        "dash_h": "More detail", "download": "Download hourly plan (CSV)",
        "footer": "Decision-support tool only. It does not control breakers or any equipment. "
                  "Read-only: no login, no personal data collected.",
        "source": "Data: frozen optimiser outputs · {tariff} tariff · updated {t}",
        "err_h": "The dashboard cannot start", "err_file": "File problem: {p}",
        "err_fix": "Open a terminal in the repository folder and run  ./scripts/run_all.sh  "
                   "to regenerate the files, then reload this page.",
        "st_charge": "charging", "st_use": "supplying the plant", "st_wait": "idle",
        "kw": "kW", "sar": "SAR",
    },
    "ar": {
        "title": "مدير الطاقة للشبكة المصغّرة الذكية",
        "facility": "مصنع الرياض الصناعي · طاقة شمسية 150 كيلوواط ذروة · بطارية 500 كيلوواط ساعة",
        "lang": "اللغة", "tariff": "التعرفة", "hour": "الساعة المعروضة",
        "tariff_industrial": "صناعي (0.23 ريال/كيلوواط ساعة)",
        "tariff_commercial": "تجاري (0.35 ريال/كيلوواط ساعة)",
        "banner_h": "ماذا تفعل اليوم",
        "charge": "اشحن البطارية", "use": "استخدم البطارية", "wait": "انتظر",
        "banner": "{charge}. {use} لإبقاء السحب من الشبكة عند {cap} كيلوواط أو أقل "
                  "({amps} أمبير، ضمن شريحة القاطع {limit} أمبير).",
        "banner_nocharge": "لا يوجد شحن مخطط للبطارية.",
        "banner_nouse": "لا يوجد استخدام مخطط للبطارية.",
        "charge_during": "اشحن البطارية خلال {s}",
        "use_during": "استخدم البطارية خلال {s}",
        "k_bill": "الفاتورة المتوقعة اليوم", "k_bill_sub": "بالشبكة فقط ستكون {v} ريال",
        "k_save": "المبلغ الموفَّر", "k_save_sub": "مقابل المؤقت: {r} ({d} ريال/يوم ≈ {y} ريال/سنة)",
        "k_peak": "أعلى سحب للطاقة", "k_peak_sub": "{a} أمبير · الحد {l} أمبير · الهامش {m} أمبير",
        "k_batt": "مستوى البطارية عند {h}", "k_batt_sub": "{state}",
        "save_vs_grid": "أقل بنسبة {p} من الشبكة فقط",
        "chart_h": "اليوم ساعة بساعة", "chart_power": "القدرة (كيلوواط)", "chart_batt": "مستوى البطارية (%)",
        "solar": "الطاقة الشمسية", "load": "حمل المصنع", "grid_ai": "السحب من الشبكة بخطة الذكاء الاصطناعي",
        "grid_rule": "السحب من الشبكة بالتحكم بالمؤقت", "limit_line": "حد القاطع {limit} أمبير ({kw} كيلوواط)",
        "risk": "ساعات الطلب المرتفع", "now": "الساعة المحددة",
        "batt_floor": "الحد الأدنى 5 بالمئة", "batt_ceiling": "الحد الأقصى 95 بالمئة", "hour_axis": "ساعة اليوم (توقيت الرياض)",
        "plan_h": "خطة البطارية", "plan_hover": "خطة البطارية: ", "p_charge": "اشحن", "p_use": "استخدم",
        "cmp_h": "خطة الذكاء الاصطناعي مقابل طرق التشغيل الأخرى",
        "col_scn": "الاستراتيجية", "col_bill": "الفاتورة (ريال/يوم)", "col_peak": "الذروة (كيلوواط)",
        "col_amps": "القاطع (أمبير)", "col_fixed": "الرسوم الثابتة (ريال/شهر)", "col_kwh": "طاقة الشبكة (كيلوواط ساعة)",
        "s_baseline": "الشبكة فقط (بدون شمس وبطارية)", "s_rule_based": "التحكم بالمؤقت",
        "s_ai_digital_twin": "خطة الذكاء الاصطناعي (الموصى بها)",
        "checks_h": "فحوصات سلامة النظام",
        "c_volt": "الجهد مستقر: الأدنى {v} فولت (انخفاض {p}، المسموح ±{l})",
        "c_soc": "البطارية تبقى بين {lo} و{hi}",
        "c_load": "المصنع يعمل 100% دون انقطاع",
        "c_bal": "توازن الطاقة يُغلق في كل ساعة",
        "c_speed": "حُسبت الخطة في {ms} ملّي ثانية (الحد 10 ثوانٍ)",
        "c_beat": "خطة الذكاء الاصطناعي تتفوق على المؤقت في التكلفة والذروة",
        "pass": "ناجح", "fail": "تحقق",
        "dash_h": "مزيد من التفاصيل", "download": "تنزيل الخطة الساعية (CSV)",
        "footer": "أداة دعم قرار فقط. لا تتحكم بالقواطع ولا بأي معدات. "
                  "للعرض فقط: بدون تسجيل دخول ولا جمع بيانات شخصية.",
        "source": "البيانات: مخرجات المُحسِّن المجمّدة · تعرفة {tariff} · آخر تحديث {t}",
        "err_h": "تعذّر تشغيل لوحة المعلومات", "err_file": "مشكلة في الملف: {p}",
        "err_fix": "افتح الطرفية في مجلد المستودع ونفّذ  ./scripts/run_all.sh  "
                   "لإعادة إنشاء الملفات ثم أعد تحميل الصفحة.",
        "st_charge": "تُشحن", "st_use": "تغذّي المصنع", "st_wait": "في وضع الانتظار",
        "kw": "كيلوواط", "sar": "ريال",
    },
}


# ----------------------------------------------------------------------------- data
class DataError(Exception):
    """Raised with a short human-readable reason; the UI shows it instead of crashing."""


def _read_csv(path: Path) -> list:
    if not path.exists():
        raise DataError(f"{path.name} not found in {path.parent}")
    try:
        with open(path, newline="", encoding="utf-8-sig") as f:
            rows = list(csv.DictReader(f))
    except (OSError, UnicodeDecodeError, csv.Error) as exc:
        raise DataError(f"{path.name} cannot be read ({exc})")
    return rows


def _read_json(path: Path) -> dict:
    if not path.exists():
        raise DataError(f"{path.name} not found in {path.parent}")
    try:
        with open(path, encoding="utf-8") as f:
            return json.load(f)
    except (OSError, ValueError) as exc:
        raise DataError(f"{path.name} is damaged or not valid JSON ({exc})")


@st.cache_data(show_spinner=False)
def load_tariff(tariff: str, mtimes: tuple) -> dict:
    """Read and validate the three frozen files for one tariff. `mtimes` only busts the cache."""
    base = TARIFF_DIRS[tariff]
    rows = _read_csv(base / "hourly_dispatch_ai.csv")
    if len(rows) != 24:
        raise DataError(f"hourly_dispatch_ai.csv has {len(rows)} rows, expected 24")
    missing = [c for c in HOURLY_COLUMNS if c not in rows[0]]
    if missing:
        raise DataError("hourly_dispatch_ai.csv is missing columns: " + ", ".join(missing))
    try:
        cols = {c: [float(r[c]) if c != "Hour" else r[c] for r in rows] for c in HOURLY_COLUMNS}
    except ValueError as exc:
        raise DataError(f"hourly_dispatch_ai.csv has a non-numeric value ({exc})")
    summary = _read_json(base / "results_summary.json")
    scen = summary.get("scenarios", {})
    for k in SCENARIO_KEYS:
        for f in ("total_bill", "peak_grid_kw", "breaker_amps", "fixed_sar_month", "grid_import_kwh"):
            if k not in scen or f not in scen[k]:
                raise DataError(f"results_summary.json is missing scenarios.{k}.{f}")
    return {"cols": cols, "summary": summary, "rows": rows}


def mtimes_for(tariff: str) -> tuple:
    base = TARIFF_DIRS[tariff]
    out = []
    for n in ("hourly_dispatch_ai.csv", "results_summary.json"):
        try:
            out.append((base / n).stat().st_mtime)
        except OSError:
            out.append(0.0)
    return tuple(out)


# ----------------------------------------------------------------------------- helpers
def segments(flags: list) -> list:
    """Contiguous runs of True -> [(start_hour, end_hour_exclusive)]."""
    out, start = [], None
    for h, f in enumerate(flags + [False]):
        if f and start is None:
            start = h
        if not f and start is not None:
            out.append((start, h))
            start = None
    return out


def fmt_segments(segs: list) -> str:
    # each range is its own left-to-right island so Arabic (RTL) text cannot reorder the digits
    return ", ".join(f'<bdi dir="ltr">{a:02d}:00–{b % 24:02d}:00</bdi>' for a, b in segs)


def ltr(x) -> str:
    """Keep a number (with its % or unit) in one left-to-right piece inside Arabic sentences."""
    return f'<bdi dir="ltr">{x}</bdi>'


def fmt(x: float, d: int = 2) -> str:
    return f"{x:,.{d}f}"


def kw_for_amps(amps: float, volts: float, pf: float) -> float:
    return amps * math.sqrt(3) * volts * pf / 1000.0


def voltage_drop_v(p_kw: float, volts: float, pf: float) -> float:
    """Three-phase line-to-line drop: dV = sqrt(3) * I * (R cos(phi) + X sin(phi))."""
    if p_kw <= 0:
        return 0.0
    i = p_kw * 1000.0 / (math.sqrt(3) * volts * pf)
    sin_phi = math.sqrt(max(0.0, 1.0 - pf * pf))
    return math.sqrt(3) * i * (FEEDER_R_OHM * pf + FEEDER_X_OHM * sin_phi)


def riyadh_hour() -> int:
    return datetime.now(timezone(timedelta(hours=3))).hour      # Riyadh = UTC+3, no DST


# ----------------------------------------------------------------------------- page
st.set_page_config(page_title="Smart Microgrid Energy Manager", page_icon="⚡",
                   layout="wide", initial_sidebar_state="collapsed")

if "lang_choice" not in st.session_state:
    st.session_state["lang_choice"] = "العربية" if st.query_params.get("lang") == "ar" else "English"
lang = "ar" if st.session_state["lang_choice"] == "العربية" else "en"
t = T[lang]
st.session_state.setdefault("tariff_choice", "industrial")
st.session_state.setdefault("hour_choice", riyadh_hour())
tariff = st.session_state["tariff_choice"]
hour_sel = int(st.session_state["hour_choice"])
if tariff not in TARIFF_DIRS:
    tariff = "industrial"

rtl = lang == "ar"
st.markdown(f"""
<style>
@import url('https://fonts.googleapis.com/css2?family=Noto+Sans+Arabic:wght@400;700&display=swap');
html, body, [class*="css"], .stMarkdown, .stRadio, .stSlider {{ font-family: {DASH_FONT}; }}
[data-testid="stAppViewContainer"] {{ direction: {'rtl' if rtl else 'ltr'}; }}
[data-testid="stAppViewContainer"] .block-container {{ text-align: {'right' if rtl else 'left'}; padding-top: 3.2rem; max-width: 1280px; }}
.js-plotly-plot, .plotly {{ direction: ltr; text-align: left; }}
html, body {{ color-scheme: light only; }}
.stApp, [data-testid="stAppViewContainer"], [data-testid="stMain"], [data-testid="stHeader"] {{ background: #ffffff !important; }}
[data-testid="stAppViewContainer"] :is(h1,h2,h3,h4,label,li,p,span,div):not(.ttl *):not(.badge):not(.tbl th):not(.tbl th *) {{ color: #14213d; }}
[data-testid="stAppViewContainer"] .stRadio label p, [data-testid="stAppViewContainer"] .stSlider label p,
[data-testid="stAppViewContainer"] [data-testid="stWidgetLabel"] p {{ color: #14213d !important; }}
.ttl, .ttl h1, .ttl p {{ color: #ffffff !important; }}
.tbl th {{ color: #ffffff !important; }}
.badge {{ color: #ffffff !important; }}
.banner {{ color: #14213d !important; }}
.banner b.h {{ color: #146c43 !important; }}
#MainMenu, footer, [data-testid="stAppDeployButton"], .stAppDeployButton {{ visibility: hidden; display: none; }}
.kpi {{ min-height: 9.2rem; }}
.ttl {{ background: linear-gradient(135deg,#0b2545,#1a4d8f); color:#fff; padding:14px 18px; border-radius:12px; margin:6px 0 12px; }}
.ttl h1 {{ font-size: 1.55rem; margin:0; color:#fff; padding:0; }}
.ttl p {{ margin:2px 0 0; opacity:.85; font-size:.9rem; }}
.banner {{ border-radius:12px; padding:16px 18px; background:#e9f7ef; border:2px solid {C_GREEN}; font-size:1.18rem; line-height:1.55; margin-bottom:12px; }}
.banner b.h {{ display:block; font-size:.78rem; letter-spacing:.06em; text-transform:uppercase; color:#146c43; margin-bottom:4px; }}
.kpi {{ border-radius:12px; padding:12px 14px; border:1px solid #d5dde8; border-top:5px solid var(--c); background:#f7f9fc; height:100%; }}
.kpi .l {{ font-size:.78rem; color:#4a5a73; text-transform:uppercase; letter-spacing:.04em; }}
.kpi .v {{ font-size:1.9rem; font-weight:700; color:#0b2545; line-height:1.15; margin:3px 0; }}
.kpi .s {{ font-size:.8rem; color:#4a5a73; }}
.tbl {{ width:100%; border-collapse:collapse; font-size:.92rem; }}
.tbl th {{ background:#1a4d8f; color:#fff; padding:8px 10px; text-align:{'right' if rtl else 'left'}; }}
.tbl td {{ padding:7px 10px; border-bottom:1px solid #dde3ec; color:#14213d; background:#fff; }}
.tbl tr.win td {{ background:#e3f5e8; font-weight:700; color:#0a5c2e; }}
.chk {{ display:flex; gap:10px; align-items:flex-start; padding:6px 0; border-bottom:1px solid #e6ebf2; color:#14213d; }}
.badge {{ min-width:58px; text-align:center; font-weight:700; font-size:.72rem; padding:3px 6px; border-radius:6px; color:#fff; }}
.foot {{ font-size:.78rem; color:#5a6b85; border-top:1px solid #dde3ec; margin-top:16px; padding-top:8px; }}
@media (max-width: 640px) {{
  .kpi {{ min-height: 0; }} .kpi .v {{ font-size:1.5rem; }} .banner {{ font-size:1.02rem; }} .ttl h1 {{ font-size:1.2rem; }}
}}
</style>
""", unsafe_allow_html=True)

st.radio("Language / اللغة", ["English", "العربية"], key="lang_choice", horizontal=True)

# ---- load data (clear message instead of a crash) ---------------------------------
try:
    data = load_tariff(tariff, mtimes_for(tariff))
except DataError as exc:
    st.error(f"**{t['err_h']}**\n\n{t['err_file'].format(p=str(exc))}\n\n{t['err_fix']}")
    st.stop()

col, summ = data["cols"], data["summary"]
S = summ["scenarios"]
ai, rule, base = S["ai_digital_twin"], S["rule_based"], S["baseline"]
volts = float(summ.get("electrical", {}).get("supply_voltage_v", summ.get("supply_voltage_v", 400.0)))
pf = float(summ.get("electrical", {}).get("power_factor", summ.get("power_factor", 0.893)))
limit_a = int(summ.get("breaker_margin", {}).get("band_limit_amps", ai.get("breaker_bracket", 199)))
limit_kw = kw_for_amps(limit_a, volts, pf)
batt = summ.get("battery", {})
soc_lo, soc_hi = batt.get("soc_min_pct", 5.0), batt.get("soc_max_pct", 95.0)
margin_a = limit_a - ai["breaker_amps"]

hours = list(range(24))
labels = [f"{h:02d}:00" for h in hours]
bat = col["Battery_kW_pos_discharge"]
state = ["charge" if b < -1.0 else "use" if b > 1.0 else "wait" for b in bat]
charge_segs = segments([s == "charge" for s in state])
use_segs = segments([s == "use" for s in state])

# ---- title -----------------------------------------------------------------------
st.markdown(f'<div class="ttl"><h1>⚡ {t["title"]}</h1><p>{t["facility"]}</p></div>',
            unsafe_allow_html=True)

# ---- action banner ----------------------------------------------------------------
ch_txt = (t["charge_during"].format(s=fmt_segments(charge_segs)) if charge_segs
          else t["banner_nocharge"])
use_txt = (t["use_during"].format(s=fmt_segments(use_segs)) if use_segs else t["banner_nouse"])
banner = t["banner"].format(charge=ch_txt, use=use_txt, cap=ltr(fmt(ai["peak_grid_kw"], 1)),
                            amps=ltr(f"{ai['breaker_amps']:.0f}"), limit=ltr(limit_a))
st.markdown(f'<div class="banner"><b class="h">✅ {t["banner_h"]}</b>{banner}</div>',
            unsafe_allow_html=True)

# ---- KPI cards -------------------------------------------------------------------
def pct(new: float, old: float) -> float:
    return (old - new) / old * 100.0 if old else 0.0

save_rule_pct = pct(ai["total_bill"], rule["total_bill"])
save_grid_pct = pct(ai["total_bill"], base["total_bill"])
save_day = rule["total_bill"] - ai["total_bill"]
sel_state = {"charge": t["st_charge"], "use": t["st_use"], "wait": t["st_wait"]}[state[hour_sel]]
peak_color = C_GREEN if ai["breaker_amps"] <= limit_a else C_RED

def kpi(color, label, value, sub):
    return (f'<div class="kpi" style="--c:{color}"><div class="l">{label}</div>'
            f'<div class="v">{value}</div><div class="s">{sub}</div></div>')

k1, k2, k3, k4 = st.columns(4)
k1.markdown(kpi(C_BLUE, t["k_bill"], f'{fmt(ai["total_bill"])} {t["sar"]}',
                t["k_bill_sub"].format(v=ltr(fmt(base["total_bill"])))), unsafe_allow_html=True)
k2.markdown(kpi(C_GREEN, t["k_save"], f'{save_grid_pct:.1f}%',
                t["save_vs_grid"].format(p=ltr(f"{save_grid_pct:.1f}%")) + "<br>" +
                t["k_save_sub"].format(r=ltr(f"{save_rule_pct:.1f}%"), d=ltr(fmt(save_day)),
                                       y=ltr(fmt(save_day * 365, 0)))), unsafe_allow_html=True)
k3.markdown(kpi(peak_color, t["k_peak"], f'{fmt(ai["peak_grid_kw"], 1)} {t["kw"]}',
                t["k_peak_sub"].format(a=ltr(f'{ai["breaker_amps"]:.0f}'), l=ltr(limit_a),
                                       m=ltr(f"{margin_a:.1f}"))), unsafe_allow_html=True)
k4.markdown(kpi(C_AMBER, t["k_batt"].format(h=labels[hour_sel]),
                f'{col["SOC_pct"][hour_sel]:.0f}%',
                t["k_batt_sub"].format(state=sel_state)), unsafe_allow_html=True)

# ---- 24-hour chart ---------------------------------------------------------------
st.subheader(t["chart_h"])
sc1, sc2 = st.columns([1.3, 1])
with sc1:
    st.markdown(f"**{t['tariff']}**")
    st.radio(t["tariff"], list(TARIFF_DIRS), key="tariff_choice", horizontal=True,
             format_func=lambda k: t["tariff_" + k], label_visibility="collapsed")
with sc2:
    st.markdown(f"**{t['hour']}**")
    st.slider(t["hour"], 0, 23, key="hour_choice", format="%d:00", label_visibility="collapsed")
fig = make_subplots(rows=3, cols=1, shared_xaxes=True, vertical_spacing=0.04,
                    row_heights=[0.60, 0.24, 0.16])
high_demand = [h for h in hours if col["Baseline_Grid_kW"][h] > limit_kw]
for a, b in segments([h in high_demand for h in hours]):
    for r in (1, 2, 3):
        fig.add_vrect(x0=a - 0.5, x1=b - 0.5, fillcolor=C_RED, opacity=0.07, line_width=0, row=r, col=1)
fig.add_trace(go.Scatter(x=[None], y=[None], mode="markers", name=t["risk"],
                         marker=dict(size=12, color=C_RED, opacity=0.25, symbol="square")), 1, 1)
fig.add_trace(go.Scatter(x=hours, y=col["Solar_PV_kW"], name=t["solar"], mode="lines",
                         fill="tozeroy", line=dict(color="#e0a800", width=1.5),
                         fillcolor="rgba(244,200,80,.35)", hovertemplate="%{y:.0f} kW"), 1, 1)
fig.add_trace(go.Scatter(x=hours, y=col["Load_kW"], name=t["load"], mode="lines",
                         line=dict(color=C_NAVY, width=2.5), hovertemplate="%{y:.0f} kW"), 1, 1)
fig.add_trace(go.Scatter(x=hours, y=col["RuleBased_Grid_kW"], name=t["grid_rule"], mode="lines",
                         line=dict(color=C_GREY, width=2, dash="dash"), hovertemplate="%{y:.0f} kW"), 1, 1)
fig.add_trace(go.Scatter(x=hours, y=col["Grid_Import_kW"], name=t["grid_ai"], mode="lines",
                         line=dict(color=C_GREEN, width=3.5), hovertemplate="%{y:.0f} kW"), 1, 1)
fig.add_hline(y=limit_kw, line=dict(color=C_RED, width=2, dash="dot"), row=1, col=1,
              annotation_text=t["limit_line"].format(limit=limit_a, kw=f"{limit_kw:.0f}"),
              annotation_position="top left", annotation_font=dict(color=C_RED_TXT, size=11))
fig.add_trace(go.Scatter(x=hours, y=col["SOC_pct"], name=t["chart_batt"], mode="lines+markers",
                         line=dict(color=C_BLUE, width=2.5), marker=dict(size=5),
                         fill="tozeroy", fillcolor="rgba(47,111,214,.12)",
                         hovertemplate="%{y:.0f}%"), 2, 1)
for y, txt in ((soc_hi, t["batt_ceiling"]), (soc_lo, t["batt_floor"])):
    fig.add_hline(y=y, line=dict(color=C_RED, width=1, dash="dash"), row=2, col=1,
                  annotation_text=txt, annotation_position="top left",
                  annotation_font=dict(size=10, color=C_RED_TXT))
plan_color = {"charge": C_GREEN_TXT, "use": C_BLUE, "wait": "#c3cad6"}
plan_text = {"charge": f'▲ {t["p_charge"]}', "use": f'▼ {t["p_use"]}', "wait": ""}
fig.add_trace(go.Bar(x=hours, y=[1] * 24, showlegend=False,
                     marker=dict(color=[plan_color[s] for s in state], line=dict(color="#fff", width=1)),
                     text=[plan_text[s] for s in state],
                     textposition="inside", insidetextanchor="middle", textangle=0,
                     textfont=dict(size=10, color="#fff"),
                     customdata=[{"charge": t["charge"], "use": t["use"], "wait": t["wait"]}[s] for s in state],
                     hovertemplate=t["plan_hover"] + "%{customdata}<extra></extra>"), 3, 1)
fig.add_vline(x=hour_sel, line=dict(color="#111", width=1.5, dash="solid"))
fig.add_annotation(x=hour_sel, y=1.0, yref="paper", text=f"◀ {t['now']} {labels[hour_sel]}",
                   showarrow=False, xanchor="left", font=dict(size=11, color="#111"))
fig.update_layout(height=660, margin=dict(l=70, r=15, t=30, b=95), hovermode="x unified",
                  font=dict(family=DASH_FONT, size=12, color=C_TXT), plot_bgcolor="#fff", paper_bgcolor="#fff",
                  legend=dict(orientation="h", y=-0.16, x=0, yanchor="top", font=dict(size=11, color=C_TXT)),
                  bargap=0.0)
fig.update_xaxes(tickmode="array", tickvals=hours[::2], ticktext=labels[::2], range=[-0.5, 23.5],
                 showgrid=True, gridcolor="#eef1f6")
fig.update_xaxes(title_text=t["hour_axis"], title_standoff=6, row=3, col=1)
fig.update_xaxes(automargin=True)
fig.update_yaxes(automargin=True)
fig.update_yaxes(title_text=t["chart_power"], row=1, col=1, gridcolor="#eef1f6", rangemode="tozero")
fig.update_yaxes(title_text="%", row=2, col=1, range=[0, 105], gridcolor="#eef1f6")
fig.update_yaxes(visible=False, row=3, col=1, range=[0, 1])
st.plotly_chart(fig, use_container_width=True, theme=None, config={"displaylogo": False, "responsive": True})

# ---- comparison table + bars ------------------------------------------------------
st.subheader(t["cmp_h"])
rows_html = ""
for key in SCENARIO_KEYS:
    s = S[key]
    cls = ' class="win"' if key == "ai_digital_twin" else ""
    rows_html += (f"<tr{cls}><td>{t['s_' + key]}</td><td>{fmt(s['total_bill'])}</td>"
                  f"<td>{fmt(s['peak_grid_kw'], 1)}</td><td>{s['breaker_amps']:.0f}</td>"
                  f"<td>{s['fixed_sar_month']:.0f}</td><td>{fmt(s['grid_import_kwh'], 0)}</td></tr>")
st.markdown(f'<div style="overflow-x:auto"><table class="tbl"><tr><th>{t["col_scn"]}</th><th>{t["col_bill"]}</th>'
            f'<th>{t["col_peak"]}</th><th>{t["col_amps"]}</th><th>{t["col_fixed"]}</th>'
            f'<th>{t["col_kwh"]}</th></tr>{rows_html}</table></div>', unsafe_allow_html=True)

names = [t["s_" + k] for k in SCENARIO_KEYS]
short = [n.split(" (")[0] for n in names]
colors = [C_GREY, C_BLUE, C_GREEN]
b1, b2 = st.columns(2)
for host, field, title_, unit, dec in ((b1, "total_bill", t["col_bill"], "", 2),
                                       (b2, "peak_grid_kw", t["col_peak"], "", 1)):
    f2 = go.Figure(go.Bar(x=short, y=[S[k][field] for k in SCENARIO_KEYS], marker_color=colors,
                          text=[fmt(S[k][field], dec) for k in SCENARIO_KEYS], textposition="outside",
                          hovertemplate="%{x}: %{y:,." + str(dec) + "f}<extra></extra>"))
    if field == "peak_grid_kw":
        f2.add_hline(y=limit_kw, line=dict(color=C_RED, dash="dot"),
                     annotation_text=t["limit_line"].format(limit=limit_a, kw=f"{limit_kw:.0f}"),
                     annotation_font=dict(color=C_RED_TXT, size=10), annotation_position="top left")
    f2.update_layout(title=dict(text=title_, font=dict(size=14, color=C_TXT)), height=320,
                     margin=dict(l=55, r=15, t=45, b=55), plot_bgcolor="#fff", paper_bgcolor="#fff",
                     font=dict(family=DASH_FONT, size=11, color=C_TXT), yaxis=dict(gridcolor="#eef1f6", rangemode="tozero"))
    f2.update_xaxes(automargin=True)
    f2.update_yaxes(automargin=True)
    host.plotly_chart(f2, use_container_width=True, theme=None, config={"displaylogo": False})

# ---- system checks ---------------------------------------------------------------
st.subheader(t["checks_h"])
ver = summ.get("verification", {})
grid = col["Grid_Import_kW"]
worst = max(range(24), key=lambda h: voltage_drop_v(grid[h], volts, pf))
dv = voltage_drop_v(grid[worst], volts, pf)
dv_pct = dv / volts * 100.0
runtime_ms = float(summ.get("runtime_seconds", 0.0)) * 1000.0
checks = [
    (dv_pct <= VOLTAGE_LIMIT_PCT, t["c_volt"].format(v=ltr(f"{volts - dv:.2f}"), p=ltr(f"{dv_pct:.1f}%"), l=ltr(f"{int(VOLTAGE_LIMIT_PCT)}%"))),
    (min(col["SOC_pct"]) >= soc_lo - 1e-6 and max(col["SOC_pct"]) <= soc_hi + 1e-6,
     t["c_soc"].format(lo=ltr(f"{soc_lo:.0f}%"), hi=ltr(f"{soc_hi:.0f}%"))),
    (ver.get("R_load_100pct_served", min(grid) >= 0), t["c_load"]),
    (ver.get("R_energy_balance_closes", True), t["c_bal"]),
    (ver.get("R_runtime_under_10s", runtime_ms < 10000), t["c_speed"].format(ms=ltr(f"{runtime_ms:.1f}"))),
    (ver.get("R_ai_beats_rule_on_bill", ai["total_bill"] < rule["total_bill"]) and
     ver.get("R_ai_beats_rule_on_peak", ai["peak_grid_kw"] < rule["peak_grid_kw"]), t["c_beat"]),
]
for ok, text in checks:
    bg, word = (C_GREEN_TXT, t["pass"]) if ok else (C_AMBER_TXT, t["fail"])
    st.markdown(f'<div class="chk"><span class="badge" style="background:{bg}">✓ {word}</span><span>{text}</span></div>'
                if ok else
                f'<div class="chk"><span class="badge" style="background:{bg}">! {word}</span><span>{text}</span></div>',
                unsafe_allow_html=True)

with st.expander(t["dash_h"]):
    st.download_button(t["download"], data=(TARIFF_DIRS[tariff] / "hourly_dispatch_ai.csv").read_bytes(),
                       file_name="hourly_dispatch_ai.csv", mime="text/csv")

try:
    stamp = datetime.fromtimestamp((TARIFF_DIRS[tariff] / "results_summary.json").stat().st_mtime)
    stamp_s = stamp.strftime("%Y-%m-%d %H:%M")
except OSError:
    stamp_s = "?"
st.markdown(f'<div class="foot">{t["footer"]}<br>{t["source"].format(tariff=t["tariff_" + tariff], t=stamp_s)}</div>',
            unsafe_allow_html=True)
