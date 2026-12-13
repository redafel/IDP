"""i18n.py - EN/AR text dictionary, colour tokens and number/bidi formatting helpers."""
from __future__ import annotations

from decimal import ROUND_HALF_DOWN, Decimal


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
  "u_a": "A", "u_v": "V", "u_kw": "kW", "u_day": "SAR/day",
  "sld_h": "Live Hourly Single-Line Diagram (SLD) — {h}", "sld_pv": "Solar PV (150 kWp)", "sld_grid": "SEC Utility Grid (400 V · ≤199 A)",
  "sld_batt": "LFP Battery (500 kWh · 5%–95%)", "sld_load": "Industrial Factory Load", "sld_bus": "400 V Plant Bus",
  "sld_note": "Arrow direction = power flow · thickness ∝ kW · amber grid line = current ≥ 189 A · dashed grey = idle",
  "vi_h": "24-Hour Feeder Voltage & Current Profile (S0 / S1 / S2)", "vi_v": "Line voltage V_LL (V)", "vi_i": "Feeder current I (A)",
  "vi_band": "±5% SEC band (380–420 V)", "vi_ref": "400 V reference", "vi_lim": "199 A band limit", "vi_warn": "Warning zone 189–199 A",
  "vi_min": "{s} minimum {v} V", "vi_pk": "{s} peak {a} A",
  "sens_h": "PV soiling, cloud derating & seasonal scaling", "soil": "PV Soiling / Cloud Derating (%)", "seas": "Annual Seasonal Scaling Factor (×)",
  "soil_res": "Extra grid draw at noon-hours: +{kw} kW · peak {pk} kW → {a} A (margin {m} A) · day bill {b} SAR ({d} vs frozen)",
  "soil_note": "Conservative sensitivity: the frozen dispatch plan is kept fixed, lost PV is drawn from the grid, and S0 is not re-derated.",
  "seas_res": "Seasonal estimate: saving {s} SAR/yr (summer-day basis {s0}) · avoided CO₂ {c} t/yr (summer-day basis {c0})",
  "dl_pdf": "Download Shift Brief (PDF)", "pdf_na": "PDF export needs the fpdf2 package; the printable HTML brief is still available.",
  "commit": "Backend Frozen Commit", "pdf_h": "Daily Shift Action Brief",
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
  "u_a": "أمبير", "u_v": "فولت", "u_kw": "كيلوواط", "u_day": "ريال/يوم",
  "sld_h": "المخطط أحادي الخط الحي — {h}", "sld_pv": "الطاقة الشمسية (150 كيلوواط ذروة)", "sld_grid": "شبكة SEC (400 فولت · حتى 199 أمبير)",
  "sld_batt": "بطارية LFP (500 كيلوواط ساعة · 5%–95%)", "sld_load": "حمل المصنع الصناعي", "sld_bus": "قضيب التوزيع 400 فولت",
  "sld_note": "اتجاه السهم = اتجاه القدرة · السماكة تتناسب مع الكيلوواط · خط الشبكة الكهرماني = تيار 189 أمبير أو أكثر · المتقطع الرمادي = انتظار",
  "vi_h": "منحنى جهد وتيار المغذّي على مدى 24 ساعة (S0 / S1 / S2)", "vi_v": "جهد الخط V_LL (فولت)", "vi_i": "تيار المغذّي I (أمبير)",
  "vi_band": "نطاق SEC ±5% (380–420 فولت)", "vi_ref": "مرجع 400 فولت", "vi_lim": "حد الشريحة 199 أمبير", "vi_warn": "منطقة التحذير 189–199 أمبير",
  "vi_min": "{s} الأدنى {v} فولت", "vi_pk": "{s} الذروة {a} أمبير",
  "sens_h": "غبار الألواح والغيوم والموسمية", "soil": "غبار الألواح / خفض الغيوم (%)", "seas": "معامل الموسمية السنوي (×)",
  "soil_res": "سحب إضافي من الشبكة في ساعات النهار: +{kw} كيلوواط · الذروة {pk} كيلوواط ← {a} أمبير (الهامش {m} أمبير) · فاتورة اليوم {b} ريال ({d} عن المجمّد)",
  "soil_note": "حساسية متحفظة: تبقى خطة التشغيل المجمّدة كما هي، ويُسحب النقص الشمسي من الشبكة، ولا يُخفَّض S0.",
  "seas_res": "التقدير الموسمي: توفير {s} ريال/سنة (أساس يوم صيفي {s0}) · ثاني أكسيد الكربون المتجنّب {c} طن/سنة (أساس يوم صيفي {c0})",
  "dl_pdf": "تحميل ملخص الوردية (PDF)", "pdf_na": "تصدير PDF يحتاج حزمة fpdf2؛ ملخص HTML للطباعة ما زال متاحاً.",
  "commit": "كوميت الباك-إند المجمّد", "pdf_h": "ملخص إجراءات الوردية اليومي",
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




def ltr(x):
    return f'<bdi dir="ltr">{x}</bdi>'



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




THEME_PAIRS = [   # (name, text, background) - every text/background pair of the light theme, checked by tests (WCAG 2.1 AA >= 4.5)
    ("Body text on page", "#0f172a", "#f8fafc"), ("Body text on card", "#0f172a", "#ffffff"),
    ("Banner text on green box", "#0f172a", "#ecfdf5"), ("Card title", "#334155", "#ffffff"),
    ("PASS pill", "#ffffff", C_GREEN_TXT), ("Table header", "#ffffff", C_NAVY),
    ("Button", "#ffffff", C_TEAL), ("Red text", C_RED_TXT, "#ffffff"), ("Amber text", C_AMBER_TXT, "#ffffff"),
    ("Sandbox badge", "#0f172a", "#fef3c7"), ("Alert box", "#0f172a", "#fff7ed"), ("Status bar", "#0f172a", "#e2e8f0"),
    ("Active tab", C_TEAL, "#f8fafc"),
]
