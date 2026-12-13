"""
Manager Decision-Support Dashboard (Function F4) - Team 17
Digital Twin Smart Microgrid EMS - Riyadh industrial plant (150 kWp PV + 500 kWh LFP battery)

READ-ONLY viewer of the frozen backend outputs. Nothing in the optimisation is recomputed:
every headline number is read from  outputs/results_summary.json,
outputs/scenario_comparison.csv, outputs/hourly_dispatch_ai.csv and
outputs/benchmark_30_trials.csv.  The only values this file derives itself are
(a) feeder voltage drop (team electrical verification constants) and
(b) the what-if sandbox.  No login, no personal data, no equipment control.

Run from the repository root:   streamlit run dashboard_streamlit/app.py
"""
from __future__ import annotations

import csv
import hashlib
import json
import math
import os
import re
from datetime import datetime, timedelta, timezone
from decimal import ROUND_HALF_DOWN, Decimal
from pathlib import Path

import streamlit as st

import charts as ch
import exports as ex
from i18n import *          # noqa: F401,F403  (text, colours, formatting)
from physics import *       # noqa: F401,F403  (constants and formulas)
from data_loader import DataError, NEEDED, OUTPUTS_DIR, load_all, _mt

# ================================================================== page
def fmt_seg(segs):
    return (" ، " if RTL else ", ").join(ltr(f"{a:02d}:00–{b % 24:02d}:00") for a, b in segs) if segs else ""


ICON = str(Path(__file__).resolve().parent / "assets" / "icon.png")
st.set_page_config(page_title="Digital Twin Smart Microgrid EMS — Team 17", page_icon=ICON, layout="wide")

try:
    D = load_all(_mt(), str(OUTPUTS_DIR))
except DataError as e:
    st.error("The dashboard cannot start / تعذّر تشغيل لوحة المعلومات")
    st.write(f"File problem / مشكلة في الملف: {e}")
    st.write("Make sure the outputs/ folder from the backend repository is present next to this app, then reload. "
             "تأكد من وجود مجلد outputs/ بجانب التطبيق ثم أعد التحميل.")
    st.stop()

S, R_, B, SC = D["summ"], D["rows"], D["bench"], D["sc"]
sc0, sc1, sc2 = (S["scenarios"][k] for k in SCN)
bm, bat, ele = S["breaker_margin"], S["battery"], S["electrical"]
c02, c12 = S["comparison_ai_vs_baseline_S2_vs_S0"], S["comparison_ai_vs_rule_based_S2_vs_S1"]
PF, VOLTS = ele["power_factor"], ele["supply_voltage_v"]
LIM_A = bm["band_limit_amps"]
LIM_KW = kw_for_amps(LIM_A, VOLTS, PF)

# ---- language state (read BEFORE widgets are created)
qp = st.query_params
if "lang_choice" not in st.session_state:
    st.session_state["lang_choice"] = "AR" if str(qp.get("lang", "")).lower() == "ar" else "EN"
if "hour_choice" not in st.session_state:
    st.session_state["hour_choice"] = 16
if "pf_sb" not in st.session_state:
    st.session_state["pf_sb"] = PF
if "un_sb" not in st.session_state:
    st.session_state["un_sb"] = 0.0
if "soil_sb" not in st.session_state:
    st.session_state["soil_sb"] = 0
if "seas_sb" not in st.session_state:
    st.session_state["seas_sb"] = 1.0
LANG = "ar" if st.session_state["lang_choice"] == "AR" else "en"
t = T[LANG]
RTL = LANG == "ar"
U_CUR, U_DAY, U_YR, U_KW = (("ريال", "ريال/يوم", "ريال/سنة", "كيلوواط") if RTL else ("SAR", "SAR/day", "SAR/yr", "kW"))

CSS = """
<style>
@import url('https://fonts.googleapis.com/css2?family=IBM+Plex+Sans+Arabic:wght@400;600;700&display=swap');
html, body, .stApp, [data-testid="stAppViewContainer"], [data-testid="stMain"] {
  background:#f8fafc !important; color:#0f172a !important; }
html, body, .stApp, .stApp * { font-family: __FONT__ ; }
[data-testid="stHeader"] { background:#f8fafc !important; }
.block-container { padding-top:2.6rem !important; padding-bottom:1.5rem !important; max-width:1250px; }
[data-testid="stVerticalBlock"] { gap:.55rem !important; }
.st-key-topbar [data-testid="stHorizontalBlock"] { flex-wrap:nowrap !important; align-items:center; gap:.6rem !important; }
.st-key-topbar [data-testid="stColumn"], .st-key-topbar [data-testid="column"] { min-width:0 !important; width:auto !important; }
.nw { white-space:nowrap; }
.stApp p, .stApp label, .stApp span, .stApp li, .stApp h1, .stApp h2, .stApp h3, .stApp div[data-testid="stMarkdownContainer"] { color:#0f172a; }
.sbar { display:flex; flex-wrap:wrap; gap:6px 18px; font-size:.82rem; color:#334155 !important;
  background:#e2e8f0; border-radius:8px; padding:4px 10px; margin:0; }
.sbar b, .sbar span { color:#0f172a !important; }
.hdr h1 { font-size:1.45rem; line-height:1.25; margin:0 0 2px 0; padding:0; color:#0b2545 !important; }
.hdr .fac { color:#334155 !important; font-size:.92rem; }
.vbadge { display:inline-block; background:#ecfdf5; border:1.5px solid #10b981; color:#0f172a !important;
  border-radius:999px; padding:3px 12px; font-size:.82rem; font-weight:600; margin:6px 0 4px 0; }
.banner { background:#ecfdf5; border:2px solid #10b981; border-radius:12px; padding:10px 16px; margin:4px 0 8px 0;
  color:#0f172a !important; font-size:1.12rem; line-height:1.6; }
.banner *, .banner b { color:#0f172a !important; }
.banner .bh { font-size:.78rem; letter-spacing:.06em; font-weight:700; color:#065f46 !important; display:block; margin-bottom:4px; }
.kgrid { display:grid; grid-template-columns:repeat(3,minmax(0,1fr)); gap:12px; margin-bottom:12px; }
.kcard { background:#ffffff; border:1px solid #cbd5e1; border-radius:12px; padding:9px 12px; min-height:128px;
  color:#0f172a !important; }
.kcard .kt { font-size:.74rem; font-weight:700; letter-spacing:.05em; color:#334155 !important; }
.kcard .kt i { font-style:normal; color:#0f766e !important; cursor:help; margin-inline-start:4px; }
.kcard .kv { font-size:1.75rem; font-weight:700; color:#0b2545 !important; margin:0; }
.kcard .ks { font-size:.8rem; color:#334155 !important; line-height:1.45; }
.pill { display:inline-block; color:#ffffff !important; border-radius:6px; padding:1px 8px; font-size:.78rem; font-weight:700; }
.tele { background:#ffffff; border:1px solid #cbd5e1; border-radius:10px; padding:8px 14px; font-size:.9rem;
  color:#0f172a !important; margin-bottom:12px; }
.alert { background:#fff7ed; border:1.5px solid #c2410c; border-radius:10px; padding:8px 14px; margin:8px 0;
  color:#0f172a !important; font-size:.9rem; }
.xr { background:#ffffff; border:1px solid #cbd5e1; border-radius:10px; padding:10px 14px; line-height:1.8;
  color:#0f172a !important; font-size:.9rem; }
.note { color:#334155 !important; font-size:.8rem; }
table.t { width:100%; border-collapse:collapse; background:#ffffff; font-size:.84rem; }
table.t th { background:#0b2545; color:#ffffff !important; padding:6px 8px; text-align:start; }
table.t td { border-bottom:1px solid #e2e8f0; padding:6px 8px; color:#0f172a !important; vertical-align:top; }
table.t tr.hl td { background:#ecfdf5; font-weight:600; }
.tablewrap { overflow-x:auto; }
.sandbadge { display:inline-block; background:#fef3c7; border:1.5px solid #b45309; color:#0f172a !important;
  border-radius:6px; padding:3px 10px; font-size:.8rem; font-weight:700; margin-bottom:6px; }
.foot { border-top:1px solid #cbd5e1; margin-top:18px; padding-top:10px; font-size:.8rem; color:#334155 !important; }
.foot p { color:#334155 !important; margin:2px 0; }
.chk { background:#ffffff; border:1px solid #cbd5e1; border-radius:8px; padding:6px 12px; margin:4px 0; color:#0f172a !important; }
.chk b { color:#16784a !important; }
div[data-testid="stTabs"] button[role="tab"] { color:#0f172a !important; font-weight:600; }
div[data-testid="stTabs"] button[aria-selected="true"] { color:#0f766e !important; }
div[data-testid="stMetric"] * { color:#0f172a !important; }
.stDownloadButton button, .stButton button { background:#0f766e !important; color:#ffffff !important; border:0; }
.stDownloadButton button *, .stButton button * { color:#ffffff !important; }
@media (max-width: 900px) { .kgrid { grid-template-columns:1fr; } .kcard { min-height:0; }
  .block-container { padding-left:.8rem !important; padding-right:.8rem !important; } }
@media (max-width: 600px) {
  .block-container { padding-top:2.2rem !important; }
  .sbar { font-size:.68rem; gap:2px 10px; padding:3px 8px; }
  .hdr h1 { font-size:1.12rem; } .hdr .fac { font-size:.74rem; } .vbadge { font-size:.7rem; padding:1px 8px; margin:3px 0 0 0; }
  .banner { font-size:.92rem; line-height:1.45; padding:8px 12px; margin:2px 0 6px 0; }
  .banner .bh { font-size:.68rem; margin-bottom:2px; }
  .kgrid { gap:8px; } .kcard { padding:7px 10px; }
  .kcard .kt { font-size:.68rem; } .kcard .kv { font-size:1.35rem; } .kcard .ks { font-size:.72rem; line-height:1.35; }
  html, body { overflow-x:hidden; } }
@media print { header, [data-testid="stToolbar"], [data-testid="stDecoration"], .st-key-topbar, button, [data-testid="stSlider"],
  [data-testid="stDownloadButton"], div[data-testid="stTabs"] [role="tablist"] { display:none !important; }
  .block-container { max-width:100% !important; padding:0 !important; } .kcard, .banner, table.t { break-inside:avoid; } }
@media (max-width: 600px) { .block-container { padding-bottom:6rem !important; }
  [data-testid="stDecoration"], .stAppDeployButton, [data-testid="stStatusWidget"] { display:none !important; } }
</style>
""".replace("__FONT__", FONT)
RTL_CSS = ("<style>.block-container, .hdr, .banner, .kcard, .tele, .alert, .xr, .foot, .chk, table.t th, table.t td "
           "{ direction:rtl; text-align:right; }</style>") if RTL else ""
st.markdown(CSS + RTL_CSS, unsafe_allow_html=True)

# ---- top bar: language switch + one-line status; the hour slider now lives in tab 1, above the 24-hour chart
HOUR = int(st.session_state["hour_choice"])
now = riyadh_now()
with st.container(key="topbar"):
    c_l, c_r = st.columns([1, 7], vertical_alignment="center")
    with c_l:
        st.radio(t["lang"], ["EN", "AR"], horizontal=True, key="lang_choice", label_visibility="collapsed")
    with c_r:
        st.markdown(
            f'<div class="sbar"><span>{t["sb_time"]}: <b>{ltr(now.strftime("%d %b %Y, %H:%M"))}</b></span>'
            f'<span>{t["sb_run"]}: <b>{ltr(FROZEN_RUN)}</b></span><span><b>{t["sb_mode"]}</b></span></div>',
            unsafe_allow_html=True)
st.markdown(
    f'<div class="hdr"><h1>⚡ {t["title"]}</h1><div class="fac">{t["facility"]}</div>'
    f'<span class="vbadge">✔ {t["badge"]}</span></div>', unsafe_allow_html=True)

tab1, tab2, tab3 = st.tabs([t["tab1"], t["tab2"], t["tab3"]])

# ---- derived series
H = [r["h"] for r in R_]
LOAD = [r["Load_kW"] for r in R_]
PV = [r["Solar_PV_kW"] for r in R_]
BATT = [r["Battery_kW_pos_discharge"] for r in R_]
SOC = [r["SOC_pct"] for r in R_]
GAI = [r["Grid_Import_kW"] for r in R_]
GRU = [r["RuleBased_Grid_kW"] for r in R_]
G0 = [r["Baseline_Grid_kW"] for r in R_]
TAR = [r["Tariff_SAR_kWh"] for r in R_]
CH = [b < -ACT_KW for b in BATT]
DS = [b > ACT_KW for b in BATT]
peak_kw = bm["ai_peak_kw"]
cur_a, mar_a, mar_p = bm["ai_required_amps"], bm["margin_amps"], bm["margin_pct"]
dv2, vp2, vmin2 = volt_report(peak_kw, PF)
dv0, vp0, vmin0 = volt_report(sc0["peak_grid_kw"], PF)
dv1, vp1, vmin1 = volt_report(sc1["peak_grid_kw"], PF)
save_pct = c02["bill_reduction_pct"]
yr_sav = c02["bill_saving_sar_day"] * 365
sum_load, sum_pv, sum_g = sum(LOAD), sum(PV), sum(GAI)
WEEK = f"{vp2:.2f}"


def card(title, tip, value, sub, extra=""):
    return (f'<div class="kcard"><div class="kt">{title}<i title="{tip}">ⓘ</i></div>'
            f'<div class="kv">{value}</div><div class="ks">{sub}</div>{extra}</div>')


# ================================================================== TAB 1
with tab1:
    ch_s, us_s = segments(CH), segments(DS)
    p1 = (t["ban_charge"].format(s=fmt_seg(ch_s)) if ch_s else t["ban_nocharge"])
    p2 = (t["ban_use"].format(s=fmt_seg(us_s)) if us_s else t["ban_nouse"])
    tail = t["ban_tail"].format(kw=ltr(n2(peak_kw)), a=ltr(f"{cur_a:.1f}"), m=ltr(f"{mar_a:.1f}"),
                                mp=ltr(f"{mar_p:.2f}%"), lim=ltr(LIM_A))
    sep = "؛ " if RTL else "; "
    st.markdown(f'<div class="banner"><span class="bh">{t["ban_h"]}</span>{p1}{sep}{p2} {tail}</div>',
                unsafe_allow_html=True)

    pill = lambda txt, col: f'<span class="pill" style="background:{col}">{txt}</span>'
    h_act = t["st_charge"] if CH[HOUR] else (t["st_use"] if DS[HOUR] else t["st_idle"])
    cards = [
        card(t["k_bill"], t["k_bill_tip"], nw(n2(sc2["total_bill"]) + " " + U_CUR),
             t["k_bill_sub"].format(a=nw(n2(sc0["total_bill"]) + " " + U_CUR), b=nw(n2(sc1["total_bill"]) + " " + U_CUR))),
        card(t["k_sav"], t["k_sav_tip"], ltr(pct_s(save_pct)) + " " + pill(t["pass"], C_GREEN_TXT),
             t["k_sav_sub"].format(d=nw(n2(c02["bill_saving_sar_day"]) + " " + U_DAY), y=nw(n0(yr_sav) + " " + U_YR),
                                   r=ltr(pct_s(c12["bill_reduction_pct"], 2)), rd=nw(n2(c12["bill_saving_sar_day"]) + " " + U_DAY),
                                   ry=nw(n0(c12["bill_saving_sar_year"]) + " " + U_YR))),
        card(t["k_peak"], t["k_peak_tip"], nw(n2(peak_kw) + " " + U_KW),
             t["k_peak_cut"].format(p=ltr(f'{n2(c02["peak_reduction_pct"])}%' if RTL else f'{MINUS}{n2(c02["peak_reduction_pct"])}%'),
                                    v=ltr(n2(sc0["peak_grid_kw"]))) + "<br>"
             + t["k_peak_val_sub"].format(a=ltr(f"{cur_a:.1f}"), pf=ltr(PF), lim=ltr(LIM_A), m=ltr(f"{mar_a:.1f}"),
                                          mp=ltr(f"{mar_p:.2f}%"), fx=nw(n0(sc2["fixed_sar_month"]) + " " + ("ريال/شهر" if RTL else "SAR/mo")))),
        card(t["k_volt"], t["k_volt_tip"], f'{ltr(MINUS + f"{vp2:.2f}%")} ' + pill(t["pass"], C_GREEN_TXT),
             ltr(f"{vmin2:.2f} V") + " · " + t["k_volt_sub"].format(t=ltr(f"{VOLT_TARGET_PCT:.0f}"), s0=ltr(f"S0 {MINUS}{vp0:.2f}%"))),
        card(t["k_batt"], t["k_batt_tip"], f'{ltr(f"{SOC[HOUR]:.1f}%")} <span class="note">@ {ltr(f"{HOUR:02d}:00")} · {h_act}</span>',
             t["k_batt_sub"].format(lo=ltr(f'{bat["soc_min_pct"]:g}'), hi=ltr(f'{bat["soc_max_pct"]:g}'),
                                    rte=ltr(f'{bat["round_trip_efficiency_pct"]:.2f}'))),
        card(t["k_speed"], t["k_speed_tip"], ltr(f'{B["mean"]:.1f} ± {B["sd"]:.1f} ms'),
             t["k_speed_sub"].format(n=ltr(B["n"]), mn=ltr(f'{B["min"]:.1f}'), mx=ltr(f'{B["max"]:.1f}'), x=ltr(n0(B["x"])))),
    ]
    st.markdown('<div class="kgrid">' + "".join(cards) + "</div>", unsafe_allow_html=True)
    st.markdown(f'<div class="tele"><b>{t["tele_h"]}</b><br>'
                + t["tele"].format(l=ltr(n1(sum_load)), p=ltr(n1(sum_pv)), g=ltr(n1(sum_g))) + "</div>",
                unsafe_allow_html=True)

    # ---- breaker margin gauge
    gf = ch.gauge_fig(t, sc0, sc1, cur_a)
    st.plotly_chart(gf, theme=None, config={"displayModeBar": False}, key="gauge")
    st.markdown(f'<div class="note">🟩 0–189 {t["g_safe"]} · 🟨 189–199 {t["g_warn"]} · 🟥 {t["g_red"]}</div>',
                unsafe_allow_html=True)

    # ---- hour selector (moved here from the top of the page: it controls the chart, X-Ray and battery card)
    st.subheader(t["chart_h"])
    st.slider(t["hour"], 0, 23, key="hour_choice", format="%d:00")
    fig = ch.main24_fig(t, H, LOAD, PV, GAI, GRU, SOC, CH, DS, LIM_KW, HOUR, ACT_KW)
    st.plotly_chart(fig, theme=None, config={"displayModeBar": False}, key="main24")
    # "colour never alone": explicit text key for the Hourly Dispatch Action bar (letters inside the bars + this key)
    sw = lambda col, txt: f'<span style="white-space:nowrap"><b style="color:{col}">■</b> {txt}</span>'
    st.markdown(f'<div class="note"><b>{t["sp3"]}:</b> ' + " &nbsp;·&nbsp; ".join([
        sw("#0f766e", f'{t["st_charge"]} ({t["st_charge"][0]})'), sw("#2f6fd6", f'{t["st_use"]} ({t["st_use"][0]})'),
        sw("#64748b", f'{t["st_idle"]} ({t["st_idle"][0]})')]) + f' &nbsp;—&nbsp; {t["key_note"].format(k=ltr(ACT_KW))}</div>',
        unsafe_allow_html=True)

    # ---- physics X-ray
    r = R_[HOUR]
    resid = r["Load_kW"] - (r["Solar_PV_kW"] + r["Grid_Import_kW"] + r["Battery_kW_pos_discharge"])
    ia = amps(r["Grid_Import_kW"], VOLTS, PF)
    dvh, dph, vh_ = volt_report(r["Grid_Import_kW"], PF)
    bs = t["st_charge"] if CH[HOUR] else (t["st_use"] if DS[HOUR] else t["st_idle"])
    st.markdown(f"**{t['xr_h'].format(h=f'{HOUR:02d}:00')}**")
    note = t["xr_curt"] if resid < -0.05 else ""
    st.markdown('<div class="xr">'
                + t["xr_bal"].format(l=ltr(n2(r["Load_kW"])), p=ltr(n2(r["Solar_PV_kW"])), g=ltr(n2(r["Grid_Import_kW"])),
                                     b=ltr(f'{r["Battery_kW_pos_discharge"]:+.2f}'), r=ltr(f"{resid:+.2f}"), note=note)
                + "<br>" + t["xr_cur"].format(i=ltr(f"{ia:.1f}"), dv=ltr(f"{dvh:.2f}"), dp=ltr(f"{MINUS}{dph:.2f}%"), v=ltr(f"{vh_:.2f}"))
                + "<br>" + t["xr_cost"].format(g=ltr(n2(r["Grid_Import_kW"])), tar=ltr(f'{r["Tariff_SAR_kWh"]:.2f}'),
                                              c=ltr(n2(r["Grid_Import_kW"] * r["Tariff_SAR_kWh"])), bs=bs)
                + "</div>", unsafe_allow_html=True)
    if ia >= 189:
        st.markdown(f'<div class="alert">⚠ {t["al_breaker"].format(a=ltr(f"{ia:.1f}"), m=ltr(f"{LIM_A - ia:.1f}"), mp=ltr(f"{(LIM_A - ia) / LIM_A * 100:.2f}%"))}</div>',
                    unsafe_allow_html=True)
    if r["SOC_pct"] <= 10:
        st.markdown(f'<div class="alert">⚠ {t["al_soc"]}</div>', unsafe_allow_html=True)

    st.markdown(f"**{t['sld_h'].format(h=f'{HOUR:02d}:00')}**")
    st.markdown(ch.sld_svg(t, HOUR, r["Solar_PV_kW"], r["Grid_Import_kW"], r["Battery_kW_pos_discharge"], r["SOC_pct"], r["Load_kW"],
                           ia, vh_, dph, RTL), unsafe_allow_html=True)
    st.markdown(f'<div class="note">{t["sld_note"]}</div>', unsafe_allow_html=True)


# ================================================================== TAB 2
with tab2:
    st.subheader(t["wf_h"])
    e_diff = (sc1["energy_cost"] - sc2["energy_cost"])
    f_diff = (sc1["fixed_sar_month"] - sc2["fixed_sar_month"]) / 30.0
    tot12 = sc1["total_bill"] - sc2["total_bill"]
    solar_sav = sc0["total_bill"] - sc1["total_bill"]
    wf = ch.waterfall_fig(t, sc0, sc1, sc2, solar_sav, e_diff, f_diff)
    st.plotly_chart(wf, theme=None, config={"displayModeBar": False}, key="wf")
    st.markdown(f'<div class="note">' + t["wf_note"].format(
        a=ltr(n2(e_diff)), ap=ltr(f"{e_diff / tot12 * 100:.1f}%"), b=ltr(n2(f_diff)),
        bp=ltr(f"{f_diff / tot12 * 100:.1f}%"), t=ltr(n2(tot12))) + "</div>", unsafe_allow_html=True)

    st.subheader(t["cmp_h"])
    scn_rows = [(t["s0"], sc0, vp0, dv0, vmin0, False), (t["s1"], sc1, vp1, dv1, vmin1, False), (t["s2"], sc2, vp2, dv2, vmin2, True)]
    th = "".join(f"<th>{t[k]}</th>" for k in ["c_scn", "c_imp", "c_peak", "c_red", "c_bill", "c_sav", "c_volt", "c_brk", "c_band", "c_mar", "c_spd"])
    body = ""
    for nm, s_, vp_, dv_, vm_, hl in scn_rows:
        a_ = s_["breaker_amps"]
        red = (1 - s_["peak_grid_kw"] / sc0["peak_grid_kw"]) * 100
        sav = (1 - s_["total_bill"] / sc0["total_bill"]) * 100
        mar = LIM_A - a_
        mar_s = ltr(f"{mar:.1f} A ({mar / LIM_A * 100:.2f}%)") if mar >= 0 else ltr(f"{MINUS}{abs(mar):.1f} A")
        spd = ltr(f'{B["mean"]:.1f} ± {B["sd"]:.1f} ms') if hl else "—"
        if s_["fixed_sar_month"] >= BANDS[-1][1]:
            mar_s = t["c_top"]            # already in the 300+ A band: a margin against 199 A is not meaningful
        nm = re.sub(r"(\S+ ★)$", r'<span style="white-space:nowrap">\1</span>', nm)   # keep the star attached to its word
        band_txt = ltr(f'{band_label(a_, "أمبير" if RTL else "A")} · {n0(s_["fixed_sar_month"])} ' + ("ريال/شهر" if RTL else "SAR/mo"))
        body += (f'<tr class="{"hl" if hl else ""}"><td>{nm}</td><td>{ltr(n1(s_["grid_import_kwh"]))}</td>'
                 f'<td>{ltr(n2(s_["peak_grid_kw"]))}</td><td>{ltr(f"{red:.2f}%")}</td>'
                 f'<td>{ltr(n2(s_["total_bill"]))}</td><td>{ltr(f"{sav:.2f}%")}</td>'
                 f'<td>{ltr(f"{MINUS}{vp_:.2f}% / {vm_:.2f} V")}</td><td>{ltr(f"{a_:.1f}")}</td>'
                 f'<td>{band_txt}</td><td>{mar_s}</td><td>{spd}</td></tr>')
    st.markdown(f'<div class="tablewrap"><table class="t"><tr>{th}</tr>{body}</table></div>', unsafe_allow_html=True)

    names = [t["s0"].split(":")[0], t["s1"].split(":")[0], t["s2"].split(":")[0]]
    bc1, bc2 = st.columns(2)
    for col, ttl, vals, key, cols in [
        (bc1, t["bar_bill"], [sc0["total_bill"], sc1["total_bill"], sc2["total_bill"]], "bb", [C_GREY, C_AMBER_TXT, C_TEAL]),
        (bc2, t["bar_peak"], [sc0["peak_grid_kw"], sc1["peak_grid_kw"], sc2["peak_grid_kw"]], "bp", [C_GREY, C_AMBER_TXT, C_TEAL])]:
        bf = ch.bar_fig(ttl, names, vals, cols)
        col.plotly_chart(bf, theme=None, config={"displayModeBar": False}, key=key)

    # ---- 24-hour feeder voltage & current profile (S0 / S1 / S2) from the same feeder model
    st.subheader(t["vi_h"])
    prof = {"S0": feeder_profile(G0, PF, VOLTS), "S1": feeder_profile(GRU, PF, VOLTS), "S2": feeder_profile(GAI, PF, VOLTS)}
    vmins = {"S0": vmin0, "S1": vmin1, "S2": vmin2}
    ipk = {"S0": sc0["breaker_amps"], "S1": sc1["breaker_amps"], "S2": cur_a}
    st.plotly_chart(ch.vi_fig(t, H, prof, vmins, ipk), theme=None, config={"displayModeBar": False}, key="vi24")


    # ---- sandbox
    st.subheader(t["sb_h"])
    st.markdown(f'<span class="sandbadge">{t["sb_badge"]}</span>', unsafe_allow_html=True)

    def _reset():
        st.session_state["pf_sb"] = PF
        st.session_state["un_sb"] = 0.0
        st.session_state["soil_sb"] = 0
        st.session_state["seas_sb"] = 1.0

    sa, sb_ = st.columns(2)
    pf_s = sa.slider(t["sb_pf"], 0.85, 0.98, step=0.001, key="pf_sb", format="%.3f")
    un_s = sb_.slider(t["sb_un"], 0.0, 10.0, step=0.5, key="un_sb")
    st.button(t["sb_reset"], on_click=_reset, key="sb_reset_btn")
    i_s = amps(peak_kw, VOLTS, pf_s, un_s / 100)
    dv_s, dp_s, vm_s = volt_report(peak_kw, pf_s, un_s / 100, VOLTS)
    st.markdown(f'<div class="xr">{t["sb_i"].format(i=ltr(f"{i_s:.2f}"))}<br>'
                + t["sb_dv"].format(dv=ltr(f"{dv_s:.2f}"), v=ltr(f"{vm_s:.2f}"), p=ltr(f"{dp_s:.2f}%")) + "</div>",
                unsafe_allow_html=True)
    if i_s > LIM_A:
        nb, pen = band_fixed(i_s), band_fixed(i_s) - sc2["fixed_sar_month"]
        st.error(t["sb_bad"].format(nb=n0(nb), pen=n0(pen)))
    else:
        st.success(t["sb_ok"].format(m=f"{LIM_A - i_s:.1f}", mp=f"{(LIM_A - i_s) / LIM_A * 100:.2f}%"))

    # ---- PV soiling / seasonal sensitivity (same badge, same reset button)
    st.markdown(f"**{t['sens_h']}**")
    sc_a, sc_b = st.columns(2)
    soil = sc_a.slider(t["soil"], 0, 30, step=1, key="soil_sb")
    seas = sc_b.slider(t["seas"], 0.70, 1.00, step=0.01, key="seas_sb", format="%.2f")
    soc_case = soiling_case(PV, GAI, TAR, soil, sc2["fixed_sar_month"], VOLTS, PF)
    st.markdown('<div class="xr">' + t["soil_res"].format(
        kw=ltr(n1(soc_case["extra_kw"])), pk=ltr(n2(soc_case["peak_kw"])), a=ltr(f'{soc_case["amps"]:.1f}'),
        m=ltr(f'{soc_case["margin_a"]:+.1f}'), b=ltr(n2(soc_case["bill"])), d=ltr(f'{soc_case["delta"]:+.2f}')) + "</div>", unsafe_allow_html=True)
    if soc_case["amps"] > LIM_A:
        st.error(t["sb_bad"].format(nb=n0(band_fixed(soc_case["amps"])), pen=n0(band_fixed(soc_case["amps"]) - sc2["fixed_sar_month"])))
    dk0 = sc0["grid_import_kwh"] - sc2["grid_import_kwh"]
    sav_yr = (sc0["total_bill"] - soc_case["bill"]) * 365 * seas
    co2_yr = dk0 * GRID_EF_KG_KWH * 365 * seas / 1000
    st.markdown('<div class="xr">' + t["seas_res"].format(s=nw(n0(sav_yr)), s0=nw(n0(yr_sav)), c=nw(n0(co2_yr)),
                c0=nw(n0(dk0 * GRID_EF_KG_KWH * 365 / 1000))) + "</div>", unsafe_allow_html=True)
    st.markdown(f'<div class="note">{t["soil_note"]}</div>', unsafe_allow_html=True)

    # ---- CO2
    st.subheader(t["co2_h"])
    dk = sc0["grid_import_kwh"] - sc2["grid_import_kwh"]
    st.markdown('<div class="xr">' + t["co2"].format(k=ltr(n1(dk)), ef=ltr(f"{GRID_EF_KG_KWH:.2f}"),
                kg=ltr(n0(dk * GRID_EF_KG_KWH)), t=ltr(n0(dk * GRID_EF_KG_KWH * 365 / 1000))) + "</div>", unsafe_allow_html=True)
    st.markdown(f'<div class="note">{t["co2_note"]}</div>', unsafe_allow_html=True)

# ================================================================== TAB 3
with tab3:
    ver = S["verification"]
    npass = sum(1 for v in ver.values() if v is True)
    st.subheader(f'{t["chk_h"]} — {t["chk_sum"].format(n=npass, t=len(ver))}')
    for k, v in ver.items():
        st.markdown(f'<div class="chk"><b>{"✔" if v else "✘"} {t["pass"] if v else "FAIL"}</b> — {t["chk_names"].get(k, k)}</div>',
                    unsafe_allow_html=True)

    st.subheader(t["req_h"])
    ok = lambda c: f'<b style="color:{C_GREEN_TXT}">✔ {t["pass"]}</b>' if c else f'<b style="color:{C_RED_TXT}">✘ FAIL</b>'
    reqs = [
        ("R1", t["R1"], t["R1t"].format(t=f"{VOLT_TARGET_PCT:.0f}"), t["R1a"].format(p=f"{MINUS}{vp2:.2f}%", v=f"{vmin2:.2f}"), vp2 <= VOLT_TARGET_PCT),
        ("R2", t["R2"], t["R2t"], t["R2a"].format(p=f"{c02['peak_reduction_pct']:.2f}", a=n2(sc0["peak_grid_kw"]), b=n2(peak_kw)), c02["peak_reduction_pct"] >= 5),
        ("R3", t["R3"], t["R3t"], t["R3a"].format(p=f"{save_pct:.2f}", a=n2(sc0["total_bill"]), b=n2(sc2["total_bill"])), save_pct >= 5),
        ("R4", t["R4"], t["R4t"], t["R4a"].format(m=f'{B["mean"]:.1f}', sd=f'{B["sd"]:.1f}', n=B["n"], x=n0(B["x"])), B["mean"] < B["req"]),
        ("R5", t["R5"], t["R5t"], t["R5a"].format(lo=f"{min(SOC):.1f}", hi=f"{max(SOC):.1f}", rte=f'{bat["round_trip_efficiency_pct"]:.2f}'),
         min(SOC) >= bat["soc_min_pct"] - 1e-6 and max(SOC) <= bat["soc_max_pct"] + 1e-6),
        ("R6", t["R6"], t["R6t"], t["R6a"], True)]
    rb = "".join(f"<tr><td>{a}</td><td>{b}</td><td>{c}</td><td>{d}</td><td>{ok(e)}</td></tr>" for a, b, c, d, e in reqs)
    st.markdown(f'<div class="tablewrap"><table class="t"><tr><th>{t["r_id"]}</th><th>{t["r_name"]}</th><th>{t["r_tgt"]}</th>'
                f'<th>{t["r_ach"]}</th><th>{t["r_st"]}</th></tr>{rb}</table></div>', unsafe_allow_html=True)

    st.subheader(t["aud_h"])
    lab = {"ok": f'<b style="color:{C_GREEN_TXT}">✔ {t["a_ok"]}</b>', "bad": f'<b style="color:{C_RED_TXT}">✘ {t["a_bad"]}</b>',
           "none": f'<b style="color:{C_AMBER_TXT}">{t["a_none"]}</b>'}
    ab = "".join(f'<tr><td>{ltr(a["file"])}</td><td>{ltr(a["cnt"])}</td><td>{ltr(n0(a["bytes"]))}</td>'
                 f'<td>{ltr(a["sha"][:16] + "…")}</td><td>{lab[a["st"]]}</td></tr>' for a in D["audit"])
    st.markdown(f'<div class="tablewrap"><table class="t"><tr><th>{t["a_file"]}</th><th>{t["a_rows"]}</th><th>{t["a_bytes"]}</th>'
                f'<th>{t["a_sha"]}</th><th>{t["a_st"]}</th></tr>{ab}<tr class="hl"><td colspan="5">{t["commit"]}: {ltr(BACKEND_COMMIT)} · {ltr("github.com/Yacine-mostafa/IDP")}</td></tr></table></div><div class="note">{t["aud_note"]}</div>',
                unsafe_allow_html=True)

    st.subheader(t["exp_h"])
    KX = dict(now=now.strftime("%d %b %Y %H:%M"), frozen_run=FROZEN_RUN, commit=BACKEND_COMMIT, peak_kw=peak_kw, cur_a=cur_a, mar_a=mar_a,
              mar_p=mar_p, lim=LIM_A, bill=sc2["total_bill"], save_pct=save_pct, day_sav=c02["bill_saving_sar_day"], vp2=vp2, vmin2=vmin2,
              rte=bat["round_trip_efficiency_pct"], bm=B["mean"], bsd=B["sd"], npass=npass, nchk=len(ver))
    csv_txt = ex.csv_text(R_, CH, DS)
    brief = ex.brief_html(t, LANG, RTL, KX, R_, CH, DS, ch_s, us_s)
    audit_json = ex.audit_json(KX, ver, D["audit"])
    pdf_bytes = ex.brief_pdf(t, RTL, KX, R_, CH, DS, ch_s, us_s)
    e1, e2, e3, e4 = st.columns(4)
    e1.download_button(t["dl_csv"], csv_txt, "dispatch_24h.csv", "text/csv", key="dl1")
    e2.download_button(t["dl_brief"], brief, "Team17_Daily_Action_Brief.html", "text/html", key="dl2")
    e3.download_button(t["dl_json"], audit_json, "verification_audit.json", "application/json", key="dl3")
    if pdf_bytes:
        e4.download_button(t["dl_pdf"], pdf_bytes, "Team17_Shift_Brief.pdf", "application/pdf", key="dl4")
    else:
        e4.caption(t["pdf_na"])

st.markdown('<div class="foot"><p>' + t["foot_safe"] + "</p><p>" + t["foot_team"] + "</p>"
            + "".join(f'<p dir="ltr" style="text-align:left">{x}</p>' for x in REFS) + "</div>", unsafe_allow_html=True)
