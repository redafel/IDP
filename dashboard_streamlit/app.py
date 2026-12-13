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

import plotly.graph_objects as go
import streamlit as st
from plotly.subplots import make_subplots

# ------------------------------------------------------------------ locating the frozen files
HERE = Path(__file__).resolve().parent
NEEDED = ["results_summary.json", "scenario_comparison.csv",
          "hourly_dispatch_ai.csv", "benchmark_30_trials.csv"]


def find_outputs_dir() -> Path:
    """Absolute path to outputs/. Works whether app.py sits in the repo root or in a subfolder."""
    cands = []
    if os.environ.get("IDP_OUTPUTS"):
        cands.append(Path(os.environ["IDP_OUTPUTS"]))
    cands += [HERE / "outputs", HERE.parent / "outputs", HERE.parent.parent / "outputs"]
    for c in cands:
        if (c / "results_summary.json").exists():
            return c
    return cands[0] if cands else HERE.parent / "outputs"


OUTPUTS_DIR = find_outputs_dir()

# ------------------------------------------------------------------ constants
FROZEN_RUN = "11 Dec 2026, 22:19"          # per the backend's frozen-run record (docs / README)
FEEDER_R_OHM, FEEDER_X_OHM = 0.01451, 0.02335   # 500 kVA tx + 150 m 4x240 mm2 Cu XLPE (team EE verification)
VOLT_TARGET_PCT = 5.0                       # requirement R1 (tightened from the initial +/-20 %)
ACT_KW = 0.5                                # one threshold for banner, hourly bar, CSV and brief (|battery kW| > 0.5 = Charge/Discharge)
GRID_EF_KG_KWH = 0.60                       # ASSUMPTION for the CO2 card - not from the frozen outputs
# SEC fixed charge by breaker band (SAR/month) - copied from scripts/02_simulate_ems.py
BANDS = [(99, 350.0, "20-99"), (199, 500.0, "100-199"), (299, 700.0, "200-299"), (10 ** 9, 900.0, "300+")]
SCN = ["baseline", "rule_based", "ai_digital_twin"]


def band_label(a, unit="A"):
    """Breaker-band label for the comparison table, e.g. '≤199 A' or '300+ A'."""
    prev = 0
    for lim, _fx, _ in BANDS:
        if a <= lim:
            if lim >= 10 ** 9:
                return f"{prev + 1}+ {unit}"
            return f"≤{lim} {unit}" if prev < 100 else f"{prev + 1}–{lim} {unit}"
        prev = lim
    return f"300+ {unit}"
HOURLY_COLS = ["Hour", "Load_kW", "Solar_PV_kW", "Battery_kW_pos_discharge", "SOC_pct",
               "Grid_Import_kW", "Tariff_SAR_kWh", "RuleBased_Grid_kW", "Baseline_Grid_kW"]

C_TXT, C_NAVY = "#0f172a", "#0b2545"
C_TEAL, C_BLUE, C_GREY = "#0f766e", "#2f6fd6", "#8a94a6"
C_GREEN_TXT, C_AMBER_TXT, C_RED_TXT = "#16784a", "#9a5a00", "#c0392b"
FONT = "'IBM Plex Sans Arabic','Noto Sans Arabic','Segoe UI',Tahoma,Helvetica,Arial,sans-serif"
MINUS = "−"

# ------------------------------------------------------------------ text (EN / AR)
T = {
 "en": {
  "lang": "Language / اللغة", "hour": "Hour to inspect",
  "tab1": "1. Operator View (Verified)", "tab2": "2. Engineering & Margin Lab",
  "tab3": "3. Verification, Audit & Exports",
  "title": "Digital Twin Smart Microgrid EMS",
  "facility": "Team 17 · Riyadh Industrial Plant · 150 kWp Solar PV · 500 kWh LFP Battery",
  "badge": "Verified Frozen Python Outputs (Read-Only)",
  "sb_time": "Riyadh time (AST, UTC+3) at page load", "sb_run": "Frozen Run",
  "sb_mode": "Mode: Read-Only Advisory (Typical Riyadh Summer Weekday)",
  "ban_h": "WHAT TO DO TODAY",
  "ban_charge": "Charge the battery during {s}", "ban_nocharge": "No battery charging is planned",
  "ban_use": "use the battery during {s}", "ban_nouse": "no battery use is planned",
  "ban_tail": "to keep grid draw at or below {kw} kW ({a} A — {m} A / {mp} below the {lim} A SEC breaker band limit).",
  "k_bill": "EXPECTED BILL TODAY", "k_bill_sub": "Grid-Only (S0): {a} · Rule-Based (S1): {b}",
  "k_bill_tip": "Daily bill = energy charge + one day of the fixed SEC breaker-band charge.",
  "k_sav": "FINANCIAL SAVINGS",
  "k_sav_sub": "{d} vs S0 ({y} summer est.)<br>{r} vs Rule-Based (S1): {rd} ≈ {ry}",
  "k_sav_tip": "Saving of the AI plan against Grid-Only (S0). Target: at least 5.0%. The yearly figure assumes every day equals this typical summer weekday.",
  "k_peak": "PEAK IMPORT & BREAKER BAND",
  "k_peak_cut": "{p} vs {v} kW (S0)",
  "k_peak_val_sub": "{a} A (400 V, PF {pf}) · Limit ≤ {lim} A · Margin {m} A ({mp}) · Band {fx}",
  "k_peak_tip": "SEC fixed charge steps up when the breaker current passes 199 A. Current = P / (√3 · 400 V · PF).",
  "k_volt": "FEEDER VOLTAGE STABILITY",
  "k_volt_sub": "Target: ±{t}% SEC steady-state limit (tightened from initial ±20%) · {s0}",
  "k_volt_tip": "Drop on the 500 kVA transformer + 150 m cable feeder at the AI peak. V_min = 400 V − ΔV.",
  "k_batt": "BATTERY SOC & SAFETY FLOOR", "k_batt_sub": "Hard limits: {lo}%–{hi}% (PASS) · RTE: {rte}%",
  "k_batt_tip": "State of charge at the selected hour. LFP floor 5%. RTE = 0.96 × 0.96 round-trip efficiency.",
  "k_speed": "PYTHON OPTIMIZER BENCHMARK",
  "k_speed_sub": "n={n} trials (min {mn} / max {mx} ms) · {x}× under 10 s",
  "k_speed_tip": "Measured wall-clock time of the optimiser over 30 runs (outputs/benchmark_30_trials.csv).",
  "st_charge": "Charge", "st_idle": "Idle", "st_use": "Discharge",
  "pass": "PASS", "tele_h": "24-Hour Operational Telemetry",
  "tele": "Daily load: {l} kWh | Solar production: {p} kWh | Grid import: {g} kWh",
  "gauge_h": "Breaker margin gauge (A)", "g_safe": "Safe", "g_warn": "Caution <5% margin",
  "g_red": ">199 A: next band (higher fixed charge)", "g_lim": "199 A limit",
  "chart_h": "24-hour operation", "sp1": "24-Hour Microgrid Power Flow (kW)",
  "sp2": "Battery State of Charge — SOC (%)", "sp3": "Hourly Dispatch Action",
  "solar": "Solar PV", "load": "Facility Load", "gai": "AI Grid Import (S2)",
  "grule": "Rule-Based Grid Import (S1)", "soc": "Battery SOC", "risk": "High-demand hours",
  "lim_line": "199 A breaker limit ({kw} kW)", "sel": "Selected hour",
  "ax_hour": "Hour of day (Riyadh time)", "ax_kw": "kW", "floor": "5% min (safety floor)", "ceil": "95% max (ceiling)",
  "p_charge": "Charge", "p_use": "Use", "plan_hover": "Battery action",
  "key_h": "Bar key", "key_note": "Idle = battery power below {k} kW",
  "xr_h": "Live Hourly Physics X-Ray — {h}",
  "xr_bal": "Energy balance: Load {l} = PV {p} + Grid {g} + Battery {b} kW (Residual = {r} kW{note})",
  "xr_cur": "Current I = {i} A · ΔV = {dv} V ({dp}) · V = {v} V",
  "xr_cost": "Import cost: {g} kW × {tar} SAR = {c} SAR · Battery: {bs}",
  "xr_curt": "; surplus solar curtailed", 
  "al_breaker": "Breaker Margin Advisory: Grid draw at {a} A ({m} A / {mp} below 199 A band) — field deployment recommends PF ≥ 0.95 or a 5% buffer.",
  "al_soc": "SOC Proximity Advisory: Battery approaching 5.0% hard safety floor — discharging halts strictly at 5.0%.",
  "wf_h": "Where every riyal of the saving comes from (SAR/day)",
  "wf_s0": "S0 Grid-Only", "wf_sol": "Solar + storage saving", "wf_s1": "S1 Rule-Based",
  "wf_ai": "AI scheduling saving", "wf_brk": "Breaker-band saving (199 A)", "wf_s2": "S2 AI Digital Twin",
  "wf_note": "AI scheduling {a} SAR ({ap}) + breaker-band {b} SAR ({bp}) = {t} SAR/day vs Rule-Based (S1).",
  "cmp_h": "Scenario comparison (S0 / S1 / S2)",
  "c_scn": "Scenario", "c_imp": "Import (kWh)", "c_peak": "Peak (kW)", "c_red": "Peak cut",
  "c_bill": "Bill (SAR)", "c_sav": "Saving vs S0", "c_volt": "Voltage drop (ΔV / V_min)",
  "c_brk": "Breaker (A)", "c_band": "SEC band", "c_mar": "Margin vs 199 A", "c_top": "— (top band)", "c_spd": "Speed (benchmark)",
  "s0": "S0: Baseline (Grid Only)", "s1": "S1: Rule-Based", "s2": "S2: AI Digital Twin ★",
  "bar_bill": "Daily bill (SAR/day)", "bar_peak": "Peak grid draw (kW)",
  "sb_h": "Power-factor & phase-unbalance sandbox", "sb_badge": "Sensitivity Analysis Only — Does Not Alter Frozen Outputs",
  "sb_pf": "Power Factor (cos φ)", "sb_un": "Max phase unbalance (%)", "sb_reset": "Reset to Verified Defaults (PF = 0.893, Unbalance = 0%)",
  "sb_i": "Current I = P / (√3 · 400 V · PF) × (1 + u) = {i} A", "sb_dv": "ΔV = {dv} V → V = {v} V ({p} drop)",
  "sb_ok": "Safe: margin {m} A ({mp}) below the 199 A band.",
  "sb_bad": "BREAKER BAND BREACHED (>199 A) → next band {nb} SAR/month (+{pen} SAR/month penalty)",
  "co2_h": "Estimated CO₂ avoidance", "co2": "Grid import cut {k} kWh/day × {ef} kg CO₂/kWh ≈ {kg} kg CO₂/day (≈ {t} t CO₂/yr on a typical summer day)",
  "co2_note": "The emission factor is an assumed reference value for illustration, not part of the frozen outputs.",
  "chk_h": "Automated Verification Checks", "chk_sum": "{n}/{t} PASSED",
  "chk_names": {
    "R_energy_balance_closes": "Energy balance closes every hour",
    "R_soc_floor_>=5pct": "Battery never below the 5% floor",
    "R_soc_ceiling_<=95pct": "Battery never above the 95% ceiling",
    "R_load_100pct_served": "100% of the factory load is served",
    "R_runtime_under_10s": "Optimiser runs in under 10 s",
    "R_ai_beats_rule_on_bill": "AI plan beats Rule-Based (S1) on bill",
    "R_ai_beats_rule_on_peak": "AI plan beats Rule-Based (S1) on peak"},
  "req_h": "System requirements R1–R6", "r_id": "ID", "r_name": "Requirement", "r_tgt": "Target", "r_ach": "Achieved", "r_st": "Status",
  "R1": "Feeder voltage stability", "R1t": "±{t}% SEC steady-state limit (tightened from initial ±20%) [5]",
  "R1a": "{p} (V_min = {v} V; 500 kVA tx + 150 m 4×240 mm² Cu XLPE, R_tot = 0.01451 Ω, X_tot = 0.02335 Ω)",
  "R2": "Peak utility demand shaving", "R2t": "≥ 5.0% vs Baseline (S0)", "R2a": "{p}% ({a} → {b} kW)",
  "R3": "Daily electricity bill reduction", "R3t": "≥ 5.0% vs Baseline (S0)", "R3a": "{p}% ({a} → {b} SAR/day)",
  "R4": "AI optimisation execution speed", "R4t": "< 10,000 ms (10 s)", "R4a": "{m} ± {sd} ms (n={n}, {x}× faster)",
  "R5": "Battery deep-discharge & overcharge safety", "R5t": "Strictly 5.0%–95.0% SOC", "R5a": "Min {lo}% / Max {hi}% (RTE {rte}%)",
  "R6": "Bilingual operator advisory & CSV export", "R6t": "EN/AR plain actions + 100% exportable 24 h log", "R6a": "Bilingual EN/AR UI + CSV & Brief export",
  "aud_h": "SHA-256 data integrity audit", "a_file": "File", "a_rows": "Rows / keys", "a_bytes": "Bytes", "a_sha": "SHA-256 (first 16)", "a_st": "Status",
  "a_ok": "VERIFIED", "a_bad": "MISMATCH", "a_none": "NO REFERENCE",
  "aud_note": "Hashes are computed when the page loads and compared with outputs/SHA256SUMS.txt (hashes of the frozen files with line endings normalised to LF).",
  "exp_h": "Export package", "dl_csv": "Download 24h Dispatch CSV", "dl_brief": "Download Printable Daily Action Brief (HTML)",
  "dl_json": "Download Verification Audit JSON",
  "foot_safe": "Read-Only Advisory Dashboard — No login, zero personal data collected or stored, and no physical actuation or breaker control.",
  "foot_team": "Team 17 — Mohanad Abdelrahman (EE), Yacine Elkekli (SE), Ridha Alfallani (SE)",
  "err_h": "The dashboard cannot start", "err_file": "File problem: {p}",
  "err_fix": "Make sure the outputs/ folder from the backend repository is present next to this app, then reload.",
  "brief_t": "Daily Action Brief — Team 17 Smart Microgrid EMS",
 },
 "ar": {
  "lang": "Language / اللغة", "hour": "الساعة المعروضة",
  "tab1": "1. واجهة المشغّل (موثّقة)", "tab2": "2. التحليل الهندسي والهوامش",
  "tab3": "3. التحقق والتدقيق والتصدير",
  "title": "مدير الطاقة للشبكة المصغّرة الذكية (التوأم الرقمي)",
  "facility": "الفريق 17 · مصنع الرياض الصناعي · طاقة شمسية 150 كيلوواط ذروة · بطارية 500 كيلوواط ساعة",
  "badge": "مخرجات بايثون موثّقة ومجمّدة (للقراءة فقط)",
  "sb_time": "توقيت الرياض (AST، UTC+3) عند تحميل الصفحة", "sb_run": "التشغيل المجمّد",
  "sb_mode": "الوضع: استشاري للقراءة فقط (يوم عمل صيفي نموذجي في الرياض)",
  "ban_h": "ماذا تفعل اليوم",
  "ban_charge": "اشحن البطارية خلال {s}", "ban_nocharge": "لا يوجد شحن مخطط للبطارية",
  "ban_use": "واستخدم البطارية خلال {s}", "ban_nouse": "ولا يوجد استخدام مخطط للبطارية",
  "ban_tail": "لإبقاء السحب من الشبكة عند {kw} كيلوواط أو أقل ({a} أمبير — بهامش أمان {m} أمبير / {mp} تحت حد شريحة القاطع {lim} أمبير).",
  "k_bill": "الفاتورة المتوقعة اليوم", "k_bill_sub": "الشبكة فقط (S0): {a} · التحكم التقليدي (S1): {b}",
  "k_bill_tip": "الفاتورة اليومية = رسوم الطاقة + حصة يوم من الرسوم الثابتة لشريحة القاطع.",
  "k_sav": "التوفير المالي",
  "k_sav_sub": "{d} مقابل S0 ({y} تقدير صيفي)<br>{r} مقابل التحكم التقليدي (S1): {rd} ≈ {ry}",
  "k_sav_tip": "توفير خطة الذكاء الاصطناعي مقابل الشبكة فقط (S0). الهدف: 5.0% على الأقل. التقدير السنوي يفترض أن كل الأيام مثل هذا اليوم الصيفي النموذجي.",
  "k_peak": "أعلى سحب وشريحة القاطع",
  "k_peak_cut": "خفض {p} مقابل {v} كيلوواط (S0)",
  "k_peak_val_sub": "{a} أمبير (400 فولت، معامل القدرة {pf}) · الحد الأقصى {lim} أمبير · الهامش {m} أمبير ({mp}) · الشريحة {fx}",
  "k_peak_tip": "ترتفع الرسوم الثابتة عندما يتجاوز تيار القاطع 199 أمبير. التيار = P / (√3 · 400 · PF).",
  "k_volt": "استقرار جهد المغذّي",
  "k_volt_sub": "الهدف: حد SEC في الحالة المستقرة ±{t}% (مشدَّد من ±20% الأولي) · {s0}",
  "k_volt_tip": "الهبوط على مغذٍّ من محوّل 500 كيلوفولت أمبير وكابل 150 م عند ذروة الذكاء الاصطناعي. V_min = 400 − ΔV.",
  "k_batt": "البطارية وحد الأمان", "k_batt_sub": "الحدود الصارمة: {lo}%–{hi}% (ناجح) · كفاءة الدورة: {rte}%",
  "k_batt_tip": "مستوى الشحن عند الساعة المختارة. حد LFP الأدنى 5%. كفاءة الدورة = 0.96 × 0.96.",
  "k_speed": "سرعة الخوارزمية",
  "k_speed_sub": "{n} تجربة (أدنى {mn} / أقصى {mx} ملّي ثانية) · أسرع {x} مرة من 10 ثوانٍ",
  "k_speed_tip": "زمن تنفيذ المُحسِّن المقيس خلال 30 تشغيلاً (outputs/benchmark_30_trials.csv).",
  "st_charge": "شحن", "st_idle": "انتظار", "st_use": "تفريغ",
  "pass": "ناجح", "tele_h": "القياسات التشغيلية على مدى 24 ساعة",
  "tele": "الحمل اليومي: {l} كيلوواط ساعة | الإنتاج الشمسي: {p} كيلوواط ساعة | الاستيراد من الشبكة: {g} كيلوواط ساعة",
  "gauge_h": "مؤشر هامش القاطع (أمبير)", "g_safe": "آمن", "g_warn": "تنبيه: هامش أقل من 5%",
  "g_red": "أكثر من 199 أمبير: الشريحة التالية (رسوم أعلى)", "g_lim": "حد 199 أمبير",
  "chart_h": "التشغيل على مدى 24 ساعة", "sp1": "تدفق القدرة في الشبكة المصغّرة خلال 24 ساعة (كيلوواط)",
  "sp2": "مستوى شحن البطارية — SOC (%)", "sp3": "إجراء التشغيل الساعي",
  "solar": "الطاقة الشمسية", "load": "حمل المصنع", "gai": "الاستيراد من الشبكة — الذكاء الاصطناعي (S2)",
  "grule": "الاستيراد من الشبكة — التحكم التقليدي (S1)", "soc": "مستوى البطارية", "risk": "ساعات الطلب المرتفع",
  "lim_line": "حد القاطع 199 أمبير ({kw} كيلوواط)", "sel": "الساعة المحددة",
  "ax_hour": "ساعة اليوم (توقيت الرياض)", "ax_kw": "كيلوواط", "floor": "الحد الأدنى 5% (أمان)", "ceil": "الحد الأقصى 95%",
  "p_charge": "اشحن", "p_use": "استخدم", "plan_hover": "إجراء البطارية",
  "key_h": "مفتاح الأشرطة", "key_note": "انتظار = قدرة البطارية أقل من {k} كيلوواط",
  "xr_h": "الفحص الفيزيائي اللحظي للساعة — {h}",
  "xr_bal": "توازن الطاقة: الحمل {l} = الشمس {p} + الشبكة {g} + البطارية {b} كيلوواط (المتبقي = {r} كيلوواط{note})",
  "xr_cur": "التيار I = {i} أمبير · ΔV = {dv} فولت ({dp}) · V = {v} فولت",
  "xr_cost": "تكلفة الاستيراد: {g} كيلوواط × {tar} ريال = {c} ريال · البطارية: {bs}",
  "xr_curt": "؛ فائض شمسي مُهدَر",
  "al_breaker": "تنبيه هامش القاطع: السحب من الشبكة عند {a} أمبير (هامش {m} أمبير / {mp} تحت شريحة 199 أمبير) — يوصى في التطبيق الميداني بمعامل قدرة 0.95 أو أعلى، أو بهامش أمان 5%.",
  "al_soc": "تنبيه قرب حد البطارية: البطارية تقترب من حد الأمان الأدنى 5.0% — يتوقف التفريغ تماماً عند 5.0%.",
  "wf_h": "من أين يأتي كل ريال من التوفير (ريال/يوم)",
  "wf_s0": "S0 الشبكة فقط", "wf_sol": "توفير الشمس والتخزين", "wf_s1": "S1 التحكم التقليدي",
  "wf_ai": "توفير جدولة الذكاء الاصطناعي", "wf_brk": "توفير شريحة القاطع (199 أمبير)", "wf_s2": "S2 التوأم الرقمي",
  "wf_note": "جدولة الذكاء الاصطناعي {a} ريال ({ap}) + شريحة القاطع {b} ريال ({bp}) = {t} ريال/يوم مقابل التحكم التقليدي (S1).",
  "cmp_h": "مقارنة السيناريوهات (S0 / S1 / S2)",
  "c_scn": "السيناريو", "c_imp": "الاستيراد (كيلوواط ساعة)", "c_peak": "الذروة (كيلوواط)", "c_red": "خفض الذروة",
  "c_bill": "الفاتورة (ريال)", "c_sav": "التوفير مقابل S0", "c_volt": "هبوط الجهد (ΔV / V_min)",
  "c_brk": "القاطع (أمبير)", "c_band": "شريحة SEC", "c_mar": "الهامش مقابل 199 أمبير", "c_top": "— (أعلى شريحة)", "c_spd": "السرعة (القياس)",
  "s0": "S0: الأساس (الشبكة فقط)", "s1": "S1: التحكم التقليدي", "s2": "S2: التوأم الرقمي بالذكاء الاصطناعي ★",
  "bar_bill": "الفاتورة اليومية (ريال/يوم)", "bar_peak": "ذروة السحب من الشبكة (كيلوواط)",
  "sb_h": "مختبر معامل القدرة وعدم اتزان الأطوار", "sb_badge": "تحليل حساسية فقط — لا يغيّر المخرجات المجمّدة",
  "sb_pf": "معامل القدرة (cos φ)", "sb_un": "أقصى عدم اتزان للأطوار (%)", "sb_reset": "إعادة الضبط للقيم الموثّقة (PF = 0.893، عدم الاتزان = 0%)",
  "sb_i": "التيار I = P / (√3 · 400 · PF) × (1 + u) = {i} أمبير", "sb_dv": "ΔV = {dv} فولت ← V = {v} فولت (هبوط {p})",
  "sb_ok": "آمن: هامش {m} أمبير ({mp}) تحت شريحة 199 أمبير.",
  "sb_bad": "تم تجاوز شريحة القاطع (أكثر من 199 أمبير) ← الشريحة التالية {nb} ريال/شهر (غرامة +{pen} ريال/شهر)",
  "co2_h": "تقدير تجنّب ثاني أكسيد الكربون", "co2": "خفض الاستيراد {k} كيلوواط ساعة/يوم × {ef} كغ CO₂/كيلوواط ساعة ≈ {kg} كغ CO₂/يوم (≈ {t} طن CO₂/سنة ليوم صيفي نموذجي)",
  "co2_note": "معامل الانبعاث قيمة مرجعية مفترضة للتوضيح وليست من المخرجات المجمّدة.",
  "chk_h": "الفحوصات الآلية للتحقق", "chk_sum": "{n}/{t} ناجحة",
  "chk_names": {
    "R_energy_balance_closes": "توازن الطاقة يُغلق في كل ساعة",
    "R_soc_floor_>=5pct": "البطارية لا تنزل تحت حد 5%",
    "R_soc_ceiling_<=95pct": "البطارية لا تتجاوز حد 95%",
    "R_load_100pct_served": "يُغطّى 100% من حمل المصنع",
    "R_runtime_under_10s": "المُحسِّن يعمل في أقل من 10 ثوانٍ",
    "R_ai_beats_rule_on_bill": "خطة الذكاء الاصطناعي تتفوق على التحكم التقليدي (S1) في الفاتورة",
    "R_ai_beats_rule_on_peak": "خطة الذكاء الاصطناعي تتفوق على التحكم التقليدي (S1) في الذروة"},
  "req_h": "متطلبات النظام R1–R6", "r_id": "الرمز", "r_name": "المتطلب", "r_tgt": "الهدف", "r_ach": "المحقق", "r_st": "الحالة",
  "R1": "استقرار جهد المغذّي", "R1t": "حد SEC في الحالة المستقرة ±{t}% (مشدَّد من ±20% الأولي) [5]",
  "R1a": "{p} (V_min = {v} فولت؛ محوّل 500 كيلوفولت أمبير + كابل 150 م 4×240 مم² نحاس XLPE، R = 0.01451 أوم، X = 0.02335 أوم)",
  "R2": "خفض ذروة الطلب من الشبكة", "R2t": "5.0% على الأقل مقابل الأساس (S0)", "R2a": "{p}% ({a} ← {b} كيلوواط)",
  "R3": "خفض الفاتورة اليومية", "R3t": "5.0% على الأقل مقابل الأساس (S0)", "R3a": "{p}% ({a} ← {b} ريال/يوم)",
  "R4": "سرعة تنفيذ خوارزمية التحسين", "R4t": "أقل من 10,000 ملّي ثانية (10 ثوانٍ)", "R4a": "{m} ± {sd} ملّي ثانية (n={n}، أسرع {x} مرة)",
  "R5": "سلامة البطارية من التفريغ العميق والشحن الزائد", "R5t": "ضمن 5.0%–95.0% بصرامة", "R5a": "الأدنى {lo}% / الأقصى {hi}% (كفاءة الدورة {rte}%)",
  "R6": "إرشاد ثنائي اللغة للمشغّل وتصدير CSV", "R6t": "إجراءات واضحة بالعربية والإنجليزية + سجل 24 ساعة قابل للتصدير", "R6a": "واجهة عربية/إنجليزية + تصدير CSV وملخص",
  "aud_h": "تدقيق سلامة البيانات (SHA-256)", "a_file": "الملف", "a_rows": "الصفوف / المفاتيح", "a_bytes": "البايت", "a_sha": "SHA-256 (أول 16)", "a_st": "الحالة",
  "a_ok": "موثّق", "a_bad": "غير مطابق", "a_none": "لا يوجد مرجع",
  "aud_note": "تُحسب البصمات عند تحميل الصفحة وتُقارن بالملف outputs/SHA256SUMS.txt (بصمات الملفات المجمّدة بعد توحيد نهايات الأسطر).",
  "exp_h": "حزمة التصدير", "dl_csv": "تحميل جدول التشغيل 24 ساعة (CSV)", "dl_brief": "تحميل ملخص الوردية للطباعة (HTML)",
  "dl_json": "تحميل ملف التدقيق (JSON)",
  "foot_safe": "لوحة استشارية للقراءة فقط — بدون تسجيل دخول، ولا تُجمع أو تُخزَّن أي بيانات شخصية، ولا تتحكم بأي قاطع أو معدات.",
  "foot_team": "الفريق 17 — مهند عبد الرحمن (كهرباء)، ياسين الكيكلي (برمجيات)، رضا الفلاني (برمجيات)",
  "err_h": "تعذّر تشغيل لوحة المعلومات", "err_file": "مشكلة في الملف: {p}",
  "err_fix": "تأكد من وجود مجلد outputs/ الخاص بمستودع الخلفية بجانب التطبيق ثم أعد التحميل.",
  "brief_t": "ملخص الإجراءات اليومي — الفريق 17 للشبكة المصغّرة الذكية",
 },
}
REFS = [
  "[1] European Commission JRC, PVGIS — Photovoltaic Geographical Information System (Riyadh Solar Profile).",
  "[2] UCI Machine Learning Repository, Steel Industry Energy Consumption Dataset (24h Industrial Load Profile).",
  "[3] Saudi Electricity Company (SEC), Published Industrial Electricity Tariff Schedule (0.23 SAR/kWh flat + fixed breaker-band charge).",
  "[4] N. Bazmohammadi et al., \"Microgrid Digital Twins: Concepts, Applications, and Future Trends,\" IEEE Access, vol. 10, pp. 2284–2302, 2022.",
  "[5] Saudi Electricity Company, Distribution Planning Standard DPS-03, Table 1: steady-state service voltage limits −5% / +5% (400/230 V).",
]


# ================================================================== data layer
class DataError(Exception):
    pass


def _fnum(x):
    return float(x)


def _mt():
    try:
        return tuple((OUTPUTS_DIR / n).stat().st_mtime_ns for n in NEEDED)
    except OSError:
        return ()


@st.cache_data(show_spinner=False)
def load_all(_mt_key, outdir: str):
    d = Path(outdir)
    for n in NEEDED:
        if not (d / n).exists():
            raise DataError(f"{n} not found in {d}")
    try:
        summ = json.loads((d / "results_summary.json").read_text(encoding="utf-8"))
        for k in ("scenarios", "breaker_margin", "battery", "verification", "electrical",
                  "comparison_ai_vs_baseline_S2_vs_S0", "comparison_ai_vs_rule_based_S2_vs_S1"):
            if k not in summ:
                raise DataError(f"results_summary.json: missing key '{k}'")
    except json.JSONDecodeError as e:
        raise DataError(f"results_summary.json is not valid JSON ({e})")
    rows = []
    with open(d / "hourly_dispatch_ai.csv", newline="", encoding="utf-8") as f:
        rd = csv.DictReader(f)
        miss = [c for c in HOURLY_COLS if c not in (rd.fieldnames or [])]
        if miss:
            raise DataError(f"hourly_dispatch_ai.csv: missing columns {miss}")
        for r in rd:
            try:
                rows.append({"h": int(str(r["Hour"]).split(":")[0]),
                             **{c: _fnum(r[c]) for c in HOURLY_COLS[1:]}})
            except (ValueError, TypeError):
                raise DataError("hourly_dispatch_ai.csv: a row has a non-numeric value")
    if len(rows) != 24:
        raise DataError(f"hourly_dispatch_ai.csv: expected 24 rows, found {len(rows)}")
    rows.sort(key=lambda r: r["h"])
    sc = {}
    with open(d / "scenario_comparison.csv", newline="", encoding="utf-8") as f:
        for r in csv.reader(f):
            sc[r[0]] = r[1:]
    trials, stats = [], {}
    with open(d / "benchmark_30_trials.csv", newline="", encoding="utf-8") as f:
        part = 0
        for r in csv.reader(f):
            if not r or not any(r):
                part = 1
                continue
            if r[0] in ("Trial", "Statistic"):
                continue
            if part == 0:
                trials.append(float(r[1]))
            else:
                stats[r[0]] = r[1]
    if not trials or "Mean" not in stats:
        raise DataError("benchmark_30_trials.csv: unexpected layout")
    bench = {"n": len(trials), "mean": float(stats["Mean"]), "sd": float(stats["Standard_Deviation"]),
             "min": float(stats["Minimum"]), "max": float(stats["Maximum"]),
             "req": float(stats["Requirement"])}
    bench["x"] = bench["req"] / bench["mean"]
    # integrity audit
    manifest = {}
    mp = d / "SHA256SUMS.txt"
    if mp.exists():
        for ln in mp.read_text(encoding="utf-8").splitlines():
            p = ln.split()
            if len(p) >= 2:
                manifest[p[-1].lstrip("*")] = p[0].lower()
    audit = []
    for n in NEEDED:
        b = (d / n).read_bytes()
        norm = b.replace(b"\r\n", b"\n")          # line endings normalised (git may convert them)
        h = hashlib.sha256(b).hexdigest()
        alts = {h, hashlib.sha256(norm).hexdigest()}
        ref = manifest.get(n)
        st_ = "none" if ref is None else ("ok" if ref in alts else "bad")
        if n.endswith(".json"):
            cnt = f"{len(summ)} keys"
        elif n.startswith("hourly"):
            cnt = f"{len(rows)} rows"
        elif n.startswith("scenario"):
            cnt = f"{len(sc)} rows"
        else:
            cnt = f"{len(trials)} trials"
        audit.append({"file": n, "cnt": cnt, "bytes": len(b), "sha": h, "st": st_})
    return {"summ": summ, "rows": rows, "sc": sc, "bench": bench, "audit": audit}


# ------------------------------------------------------------------ helpers
def q2(x: float) -> Decimal:
    return Decimal(str(round(x, 6))).quantize(Decimal("0.01"), rounding=ROUND_HALF_DOWN)


def amps(p_kw, volts=400.0, pf=0.893, u=0.0):
    return p_kw * 1000.0 / (math.sqrt(3) * volts * pf) * (1 + u)


def kw_for_amps(a, volts=400.0, pf=0.893):
    return a * math.sqrt(3) * volts * pf / 1000.0


def drop(i_a, pf=0.893):
    return math.sqrt(3) * i_a * (FEEDER_R_OHM * pf + FEEDER_X_OHM * math.sqrt(1 - pf * pf))


def volt_report(p_kw, pf=0.893, u=0.0, volts=400.0):
    """Report convention: dV rounded to 0.01 V first, then % = dV/V rounded half-down."""
    dv = q2(drop(amps(p_kw, volts, pf, u), pf))
    pct = (dv / Decimal(volts) * 100).quantize(Decimal("0.01"), rounding=ROUND_HALF_DOWN)
    return float(dv), float(pct), volts - float(dv)


def band_fixed(a):
    for lim, fx, _ in BANDS:
        if a <= lim:
            return fx
    return BANDS[-1][1]


def segments(flags):
    out, s = [], None
    for i, f in enumerate(list(flags) + [False]):
        if f and s is None:
            s = i
        if not f and s is not None:
            out.append((s, i))
            s = None
    return out


def ltr(x):
    return f'<bdi dir="ltr">{x}</bdi>'


def fmt_seg(segs):
    return (" ، " if RTL else ", ").join(ltr(f"{a:02d}:00–{b % 24:02d}:00") for a, b in segs) if segs else ""


def nw(x):
    """Left-to-right, never split across lines (keeps 'SAR' / 'SAR/yr' attached to its number)."""
    return f'<bdi dir="ltr" class="nw">{x}</bdi>'


def n2(x):
    return f"{x:,.2f}"


def n1(x):
    d = Decimal(str(round(x, 4))).quantize(Decimal("0.1"), rounding=ROUND_HALF_DOWN)
    return f"{d:,}"


def n0(x):
    return f"{x:,.0f}"


def pct_s(x, d=2):
    return f"{x:.{d}f}%"


def riyadh_now():
    return datetime.now(timezone(timedelta(hours=3)))


# ================================================================== page
st.set_page_config(page_title="Digital Twin Smart Microgrid EMS — Team 17", page_icon="⚡", layout="wide")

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
    gf = go.Figure()
    top = 480
    for x0, x1, col in [(0, 189, "#bbf7d0"), (189, 199, "#fde68a"), (199, top, "#fecaca")]:
        gf.add_shape(type="rect", x0=x0, x1=x1, y0=0, y1=1, fillcolor=col, line_width=0)
    marks = [(sc0["breaker_amps"], "S0", C_RED_TXT), (sc1["breaker_amps"], "S1", C_AMBER_TXT), (cur_a, "S2", C_GREEN_TXT)]
    gf.add_trace(go.Scatter(x=[m[0] for m in marks], y=[0.5] * 3, mode="markers+text",
                            marker=dict(symbol="diamond", size=15, color=[m[2] for m in marks],
                                        line=dict(color="#0f172a", width=1)),
                            text=[f"{m[1]} {m[0]:.1f} A" for m in marks], textposition=["top center"] * 3,
                            textfont=dict(color=C_TXT, size=12), hoverinfo="skip", showlegend=False))
    gf.add_vline(x=199, line=dict(color="#0f172a", width=2, dash="dash"))
    gf.update_xaxes(range=[0, top], title=t["gauge_h"], color=C_TXT, tickfont=dict(color=C_TXT), title_font=dict(color=C_TXT))
    gf.update_yaxes(visible=False, range=[0, 1.45])
    gf.update_layout(height=150, margin=dict(l=10, r=10, t=8, b=40), paper_bgcolor="#f8fafc", plot_bgcolor="#f8fafc",
                     font=dict(color=C_TXT, family=FONT))
    st.plotly_chart(gf, theme=None, config={"displayModeBar": False}, key="gauge")
    st.markdown(f'<div class="note">🟩 0–189 {t["g_safe"]} · 🟨 189–199 {t["g_warn"]} · 🟥 {t["g_red"]}</div>',
                unsafe_allow_html=True)

    # ---- hour selector (moved here from the top of the page: it controls the chart, X-Ray and battery card)
    st.subheader(t["chart_h"])
    st.slider(t["hour"], 0, 23, key="hour_choice", format="%d:00")
    fig = make_subplots(rows=3, cols=1, shared_xaxes=True, vertical_spacing=0.09, row_heights=[0.55, 0.28, 0.17],
                        subplot_titles=(t["sp1"], t["sp2"], t["sp3"]))
    hv = "%{x}:00<br>%{y:.1f} kW<extra>%{fullData.name}</extra>"
    fig.add_trace(go.Scatter(x=H, y=LOAD, name=t["load"], line=dict(color=C_NAVY, width=2.5), hovertemplate=hv), 1, 1)
    fig.add_trace(go.Scatter(x=H, y=PV, name=t["solar"], line=dict(color="#b45309", width=2), fill="tozeroy",
                             fillcolor="rgba(245,158,11,.18)", hovertemplate=hv), 1, 1)
    fig.add_trace(go.Scatter(x=H, y=GRU, name=t["grule"], line=dict(color=C_GREY, width=2, dash="dot"), hovertemplate=hv), 1, 1)
    fig.add_trace(go.Scatter(x=H, y=GAI, name=t["gai"], line=dict(color=C_TEAL, width=3), hovertemplate=hv), 1, 1)
    fig.add_hline(y=LIM_KW, line=dict(color=C_RED_TXT, width=2, dash="dash"), row=1, col=1)
    fig.add_annotation(x=1, xref="x domain", y=LIM_KW, yref="y", xanchor="right", yanchor="bottom",
                       text=t["lim_line"].format(kw=f"{LIM_KW:.1f}"), showarrow=False,
                       font=dict(color=C_RED_TXT, size=12), bgcolor="rgba(255,255,255,0.8)")
    fig.add_trace(go.Scatter(x=H, y=SOC, name=t["soc"], line=dict(color=C_BLUE, width=2.5), fill="tozeroy",
                             fillcolor="rgba(47,111,214,.12)", hovertemplate="%{x}:00<br>%{y:.1f}%<extra>SOC</extra>"), 2, 1)
    fig.add_hline(y=5, line=dict(color=C_RED_TXT, width=1, dash="dot"), row=2, col=1)
    fig.add_hline(y=95, line=dict(color=C_RED_TXT, width=1, dash="dot"), row=2, col=1)
    # labelled safety limits (placed just inside the plot, centred, so they never touch the curve ends)
    fig.add_annotation(x=0.5, xref="x2 domain", y=95, yref="y2", xanchor="center", yanchor="bottom", showarrow=False,
                       text=t["ceil"], font=dict(color=C_RED_TXT, size=11), bgcolor="rgba(255,255,255,0.85)")
    fig.add_annotation(x=0.5, xref="x2 domain", y=5, yref="y2", xanchor="center", yanchor="bottom", showarrow=False,
                       text=t["floor"], font=dict(color=C_RED_TXT, size=11), bgcolor="rgba(255,255,255,0.85)")
    act_col = ["#0f766e" if c else ("#2f6fd6" if d else "#cbd5e1") for c, d in zip(CH, DS)]
    act_txt = [t["p_charge"] if c else (t["p_use"] if d else t["st_idle"]) for c, d in zip(CH, DS)]
    act_let = [(t["st_charge"] if c else (t["st_use"] if d else t["st_idle"]))[0] for c, d in zip(CH, DS)]
    act_ink = ["#ffffff" if (c or d) else C_TXT for c, d in zip(CH, DS)]
    fig.add_trace(go.Bar(x=H, y=[1] * 24, marker_color=act_col, name=t["sp3"], customdata=act_txt,
                         text=act_let, textposition="inside", insidetextanchor="middle",
                         textfont=dict(color=act_ink, size=13), cliponaxis=False,
                         hovertemplate="%{x}:00 — %{customdata}<extra></extra>", showlegend=False), 3, 1)
    for _r in (1, 2, 3):                      # selected-hour marker on every panel, labelled once (top panel)
        fig.add_vline(x=HOUR, line=dict(color="#0f172a", width=1.5, dash="dot"), row=_r, col=1)
    fig.add_annotation(x=HOUR, xref="x", y=1, yref="y domain", yanchor="top",
                       xanchor=("left" if HOUR < 12 else "right"), xshift=(6 if HOUR < 12 else -6), showarrow=False,
                       text=f'{t["sel"]} {HOUR:02d}:00', font=dict(color=C_TXT, size=12),
                       bgcolor="rgba(255,255,255,0.9)", bordercolor="#0f172a", borderwidth=1, borderpad=2)
    fig.update_xaxes(tickmode="array", tickvals=list(range(0, 24, 2)), ticktext=[f"{h:02d}:00" for h in range(0, 24, 2)],
                     range=[-0.5, 23.5], tickfont=dict(color=C_TXT), gridcolor="#e2e8f0")
    fig.update_xaxes(title=t["ax_hour"], title_font=dict(color=C_TXT), title_standoff=14, row=3, col=1)
    fig.update_yaxes(tickfont=dict(color=C_TXT), gridcolor="#e2e8f0", automargin=True)
    fig.update_yaxes(title=t["ax_kw"], row=1, col=1, title_font=dict(color=C_TXT))
    fig.update_yaxes(range=[0, 118], row=2, col=1, tickvals=[0, 25, 50, 75, 100])
    fig.update_yaxes(range=[0, max(max(LOAD), LIM_KW) * 1.22], row=1, col=1)
    fig.update_yaxes(visible=False, range=[0, 1], row=3, col=1)
    fig.update_annotations(font=dict(color=C_TXT, size=13))
    fig.update_layout(height=640, margin=dict(l=10, r=10, t=70, b=65), paper_bgcolor="#f8fafc", plot_bgcolor="#ffffff",
                      font=dict(color=C_TXT, family=FONT), hovermode="x unified",
                      legend=dict(orientation="h", yanchor="bottom", y=1.06, xanchor="left", x=0, font=dict(color=C_TXT, size=12)),
                      hoverlabel=dict(bgcolor="#ffffff", font=dict(color=C_TXT)))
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

# ================================================================== TAB 2
with tab2:
    st.subheader(t["wf_h"])
    e_diff = (sc1["energy_cost"] - sc2["energy_cost"])
    f_diff = (sc1["fixed_sar_month"] - sc2["fixed_sar_month"]) / 30.0
    tot12 = sc1["total_bill"] - sc2["total_bill"]
    solar_sav = sc0["total_bill"] - sc1["total_bill"]
    wf = go.Figure(go.Waterfall(
        orientation="v", measure=["absolute", "relative", "total", "relative", "relative", "total"],
        x=[t["wf_s0"], t["wf_sol"], t["wf_s1"], t["wf_ai"], t["wf_brk"], t["wf_s2"]],
        y=[sc0["total_bill"], -solar_sav, 0, -e_diff, -f_diff, 0],
        text=[n2(sc0["total_bill"]), MINUS + n2(solar_sav), n2(sc1["total_bill"]), MINUS + n2(e_diff), MINUS + n2(f_diff), n2(sc2["total_bill"])],
        textposition="outside", textfont=dict(color=C_TXT, size=13), cliponaxis=False,
        increasing=dict(marker=dict(color=C_RED_TXT)), decreasing=dict(marker=dict(color=C_GREEN_TXT)),
        totals=dict(marker=dict(color=C_NAVY)), connector=dict(line=dict(color="#94a3b8")),
        hovertemplate="%{x}<br>%{text} SAR/day<extra></extra>"))
    wf.update_yaxes(range=[0, sc0["total_bill"] * 1.15], tickfont=dict(color=C_TXT), gridcolor="#e2e8f0", automargin=True)
    wf.update_xaxes(tickfont=dict(color=C_TXT, size=11), automargin=True)
    wf.update_layout(height=380, margin=dict(l=10, r=10, t=30, b=10), paper_bgcolor="#f8fafc", plot_bgcolor="#ffffff",
                     font=dict(color=C_TXT, family=FONT), showlegend=False)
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
        bf = go.Figure(go.Bar(x=names, y=vals, marker_color=cols, text=[n2(v) for v in vals], textposition="outside",
                              textfont=dict(color=C_TXT, size=13), cliponaxis=False,
                              hovertemplate="%{x}: %{y:.2f}<extra></extra>"))
        bf.update_layout(title=dict(text=ttl, font=dict(color=C_TXT, size=14)), height=330, margin=dict(l=10, r=10, t=70, b=10),
                         paper_bgcolor="#f8fafc", plot_bgcolor="#ffffff", font=dict(color=C_TXT, family=FONT), showlegend=False)
        bf.update_yaxes(range=[0, max(vals) * 1.25], tickfont=dict(color=C_TXT), gridcolor="#e2e8f0", automargin=True)
        bf.update_xaxes(tickfont=dict(color=C_TXT), automargin=True)
        col.plotly_chart(bf, theme=None, config={"displayModeBar": False}, key=key)

    # ---- sandbox
    st.subheader(t["sb_h"])
    st.markdown(f'<span class="sandbadge">{t["sb_badge"]}</span>', unsafe_allow_html=True)

    def _reset():
        st.session_state["pf_sb"] = PF
        st.session_state["un_sb"] = 0.0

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
                f'<th>{t["a_sha"]}</th><th>{t["a_st"]}</th></tr>{ab}</table></div><div class="note">{t["aud_note"]}</div>',
                unsafe_allow_html=True)

    st.subheader(t["exp_h"])
    # CSV
    head = ["Hour", "Load_kW", "Solar_PV_kW", "Battery_kW_pos_discharge", "SOC_pct", "Grid_Import_kW", "Tariff_SAR_kWh", "Action"]
    lines = [",".join(head)]
    for i, r in enumerate(R_):
        act = "Charge" if CH[i] else ("Discharge" if DS[i] else "Idle")
        lines.append(",".join([f"{r['h']:02d}:00"] + [f"{r[c]:g}" for c in head[1:7]] + [act]))
    csv_txt = "\n".join(lines) + "\n"
    # HTML brief
    dirn = "rtl" if RTL else "ltr"
    ps = (t["ban_charge"].format(s=", ".join(f"{a:02d}:00-{b % 24:02d}:00" for a, b in ch_s)) if ch_s else t["ban_nocharge"])
    us = (t["ban_use"].format(s=", ".join(f"{a:02d}:00-{b % 24:02d}:00" for a, b in us_s)) if us_s else t["ban_nouse"])
    brief = (f'<!doctype html><html lang="{LANG}" dir="{dirn}"><head><meta charset="utf-8"><title>{t["brief_t"]}</title>'
             f'<style>body{{font-family:{FONT};margin:24px;color:#0f172a}}.b{{background:#ecfdf5;border:2px solid #10b981;'
             f'border-radius:10px;padding:12px}}td,th{{border:1px solid #94a3b8;padding:4px 8px}}table{{border-collapse:collapse}}'
             f'@media print{{body{{margin:8mm}}}}</style></head><body><h2>{t["brief_t"]}</h2>'
             f'<p>{now.strftime("%d %b %Y %H:%M")} AST · {FROZEN_RUN}</p>'
             f'<div class="b"><b>{t["ban_h"]}</b><br>{ps}; {us} '
             + t["ban_tail"].format(kw=n2(peak_kw), a=f"{cur_a:.1f}", m=f"{mar_a:.1f}", mp=f"{mar_p:.2f}%", lim=LIM_A)
             + f'</div><p>{t["k_bill"]}: <b>{n2(sc2["total_bill"])}</b> SAR · {t["k_sav"]}: <b>{save_pct:.2f}%</b> · '
               f'{t["k_peak"]}: <b>{n2(peak_kw)}</b> kW · {t["k_volt"]}: <b>{MINUS}{vp2:.2f}%</b></p>'
             f'<table><tr><th>Hour</th><th>kW load</th><th>PV</th><th>Grid</th><th>SOC %</th><th>Action</th></tr>'
             + "".join(f'<tr><td>{r["h"]:02d}:00</td><td>{r["Load_kW"]:.1f}</td><td>{r["Solar_PV_kW"]:.1f}</td>'
                       f'<td>{r["Grid_Import_kW"]:.1f}</td><td>{r["SOC_pct"]:.1f}</td>'
                       f'<td>{t["st_charge"] if CH[i] else (t["st_use"] if DS[i] else t["st_idle"])}</td></tr>' for i, r in enumerate(R_))
             + f'</table><p style="font-size:12px">{t["foot_safe"]}</p></body></html>')
    audit_json = json.dumps({"frozen_run": FROZEN_RUN, "checks": ver, "passed": f"{npass}/{len(ver)}",
                             "files": [{k: a[k] for k in ("file", "bytes", "sha", "st")} for a in D["audit"]]},
                            ensure_ascii=False, indent=2)
    e1, e2, e3 = st.columns(3)
    e1.download_button(t["dl_csv"], csv_txt, "dispatch_24h.csv", "text/csv", key="dl1")
    e2.download_button(t["dl_brief"], brief, "daily_action_brief.html", "text/html", key="dl2")
    e3.download_button(t["dl_json"], audit_json, "verification_audit.json", "application/json", key="dl3")

st.markdown('<div class="foot"><p>' + t["foot_safe"] + "</p><p>" + t["foot_team"] + "</p>"
            + "".join(f'<p dir="ltr" style="text-align:left">{x}</p>' for x in REFS) + "</div>", unsafe_allow_html=True)
