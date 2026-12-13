# Final-report text package (dashboard workstream)


> Numbers are from the frozen outputs (commit e24eb26): 462.90 SAR, 121.48 kW, 196.4 A, 40.15 %, 4.93 %, −1.99 %,
> 6.7 ± 0.2 ms, 7/7 PASS.

## 0. Identity block
**Name Ridha Alfallani:** 
**University e-mail:** 230504553@st.atlas.edu.tr  

## 1. User Manual 

**Where to open it.** https://idpproject.streamlit.app/ — add `?lang=ar` to the address for Arabic, or use the
**EN / AR** switch at the top-left of every screen. The page is read-only: no login, no personal data, and it cannot
control any equipment or breaker.

**Top bar.** One line showing Riyadh time at page load, the frozen-run timestamp and the operating mode
(read-only advisory, typical Riyadh summer weekday).

**Tab 1 — Operator View (Verified).**
- *Action banner (green box):* the plain-language plan for today — when to charge the battery, when to use it, and the
  grid draw to stay under. An hour counts as Charge or Discharge only when the battery power is above 0.5 kW.
- *Six KPI cards:* expected bill (462.90 SAR), financial savings (40.15 % vs grid-only, 4.93 % vs rule-based),
  peak import and breaker band (121.48 kW, 196.4 A against the 199 A limit), feeder voltage (−1.99 %, limit ±5 %),
  battery state of charge at the selected hour, and optimiser speed (6.7 ± 0.2 ms). The ⓘ marks show a short explanation.
- *24-hour telemetry line,* then the *Breaker Margin Gauge* (green = safe, amber = under 5 % margin, red = next band).
- *24-hour chart* with its **Hour to inspect** slider directly above it: power flow, battery state of charge with the
  5 % and 95 % safety lines, and the hourly Charge / Discharge / Idle bar (letters C / D / I and a text key, so colour is
  never the only cue).
- *Live Hourly Physics X-Ray* for the selected hour (energy balance, current, voltage drop, cost) and amber
  advisories when the breaker margin is thin or the battery is near its floor.

**Tab 2 — Engineering & Margin Lab.** The *financial waterfall* (where each riyal of saving comes from), the
*S0 / S1 / S2 comparison table* with bar charts, the *power-factor and phase-unbalance sandbox* (sensitivity analysis
only; the Reset button restores PF = 0.893 and 0 % unbalance) and the *CO₂ estimate* (assumed 0.60 kg/kWh).

**Tab 3 — Verification, Audit & Exports.** The *7/7 automated checks*, the *requirements table R1–R6*, the
*SHA-256 data-integrity audit* (VERIFIED / MISMATCH / NO REFERENCE per file) and three downloads: the 24-hour dispatch
CSV, the printable Daily Action Brief (HTML) and the verification audit JSON.

## 2. Limitations 

1. **One typical day.** Results are for a typical Riyadh summer weekday; the yearly figures (e.g. 8,756 SAR/yr vs rule-based)
   assume every day equals that day.
2. **Scaled, partly synthetic inputs.** The UCI steel-plant load profile is scaled to a 282 kW facility peak, and the PV
   profile is normalised to its own peak hour before being applied to 150 kWp (output at the peak hour therefore equals
   the 150 kW rating; the temperature derating shapes the profile but does not lower its absolute peak). Both are
   modelling choices in `scripts/01_build_dataset.py`, documented here for transparency; the frozen outputs were not changed.
3. **“AI” means optimisation.** The optimiser is a deterministic search with look-ahead, not a trained machine-learning model.
4. **Simplified electrical model.** Feeder voltage drop uses fixed team-verified constants (R = 0.01451 Ω, X = 0.02335 Ω) and
   a single power factor (0.893); the dashboard does not model harmonics, faults or load-flow beyond that feeder.
5. **Tariff scope.** The SEC industrial energy rate and breaker-band fixed charges are as modelled by the backend; the
   dashboard does not re-derive them.
6. **CO₂ factor is an assumption** (0.60 kg/kWh), not part of the frozen outputs.
7. **Read-only advisory.** The dashboard recommends; it does not actuate equipment.
8. **Small usability check.** The five-second test used n = 5 attempts (see the test record) and is informal.
9. **Hash audit scope.** `SHA256SUMS.txt` stores hashes of the LF-normalised files; the backend repository stores three of the
   CSVs with CRLF line endings (content identical). The audit accepts either form.

## 3. AI-tool disclosure 


Generative AI (Claude, Anthropic) was used as a coding, review and drafting assistant for the dashboard workstream:
suggesting and revising Streamlit/Plotly code in `dashboard_streamlit/app.py`, checking Arabic (RTL) wording, drafting the
architecture diagram and documentation, and reviewing the interface against an accessibility checklist.
The backend optimiser and all numerical results were produced by running the Python scripts on the real source data
(PVGIS-SARAH3 and the UCI Steel Industry dataset); no figure was generated or estimated by an AI assistant.
The dashboard reads the frozen outputs and recomputes only the feeder voltage drop and the what-if sandbox.
Values quoted in this report — 462.90 SAR, 121.48 kW, 196.4 A, 40.15 %, 4.93 %, −1.99 %, 6.7 ± 0.2 ms, 7/7 checks
passed — were read directly from the frozen files and the running dashboard. All AI-suggested changes were reviewed,
tested by running the application, and accepted or rejected by the team member responsible. The text of this section
was checked by the author against the repository history.

## 4. Project timeline 

| Date (2026) | Milestone | Evidence |
|---|---|---|
| 11 Dec, 11:34 | Backend started: data pipeline, optimiser, benchmark | Yacine-mostafa/IDP, first commit |
| 11 Dec, 11:54–11:55 | Tariff model corrected; handover note to the dashboard developer | commits "Correct the dashboard's tariff model…", "Add handover note…" |
| 11 Dec, 22:19 | **Frozen final run** (outputs/ fixed) | commit "FROZEN FINAL RUN – 11 Dec 2026 22:19" |
| 11 Dec, 23:05 | QA round 2: dashboard reads the frozen outputs | commit "QA round 2…" |
| 12 Dec, 00:05 | Dashboard footer/roles corrected | commit "Correct Ridha's role…" |
| 13 Dec, 02:46 | QA round 3: voltage criterion tightened (±20 % → ±5 %), mobile fit fixed | commit "QA round 3…" |
| 13 Dec, 06:49 | Feeder-impedance basis stated on the voltage card; final handover | commit "Final handover message…" |
| 13 Dec, 09:12 | Closing items for the report finalised | commit "Finalise the five closing items…" |
| 13 Dec, 17:11 | Dashboard repository updated (redafel/IDP, "debugging 3") | redafel/IDP |
| 13 Dec | This revision: unified battery-action threshold, Arabic RTL fixes, charts, SHA audit check against e24eb26 | this package |



## 5. What we learnt — interdisciplinary reflection 



Working across electrical and software engineering showed me that most of our problems were not about code or about
circuits, but about *wording a number so two people read it the same way*. Four real examples from this project:

1. **One limit, three names.** The electrical side gave us a ±5 % voltage limit and a 199 A breaker band. The first
   dashboard text called the voltage limit a “design limit” and the standards in our notes disagreed (±10 % in one,
   ±5 % in the SEC distribution standard). We resolved it by tracing the figure to the SEC steady-state limit and citing it,
   instead of attributing it to the wrong standard. Lesson: an engineering number is only useful with its source attached.
2. **The same operator instruction in two places.** The green action box said “charge 12:00–14:00” while the hourly bar
   showed hour 13 as idle, because a −0.22 kW battery value was counted as “charging” by one rule and ignored by another.
   Lesson: derive every display of a decision from one shared rule (we now use a single 0.5 kW threshold).
3. **A symbol that flips in Arabic.** In the right-to-left page, “≤ 199 A” displayed as “≥ 199”, which reads as the opposite
   of the safety condition. Lesson: for safety information, wording must survive the language and the layout, and a
   reviewer who reads the other language catches what the author cannot.
4. **Hashes that “fail” for a harmless reason.** The integrity audit compared SHA-256 values, and three of four files
   differed from the backend repository — only because of Windows versus Unix line endings. The content was identical.
   Lesson: an integrity check must state exactly what it hashes (we documented “LF-normalised”), otherwise a false alarm
   erodes trust in the real ones.

From the software side I learnt to ask the electrical engineer “what is the margin an operator can act on?” (2.6 A, 1.33 %)
rather than only “what is the limit?”. From the electrical side, the lesson was that a correct model still needs a
plain-language message — “charge here, use there, stay under 121.48 kW” — before anyone can use it.
If I did the project again I would agree the wording of every limit, unit and symbol between the two disciplines
*before* building the interface, and test the Arabic and the phone layout from the first version rather than the last.
[Add one sentence about a moment from your own work on the team.]

## 6. References (IEEE) — accessed Dec. 13, 2026

[1] Streamlit Inc., “st.plotly_chart,” *Streamlit Documentation*. [Online]. Available:
https://docs.streamlit.io/develop/api-reference/charts/st.plotly_chart (accessed Dec. 13, 2026).

[2] Streamlit Inc., “App dependencies for your Community Cloud app,” *Streamlit Documentation*. [Online]. Available:
https://docs.streamlit.io/deploy/streamlit-community-cloud/deploy-your-app/app-dependencies (accessed Dec. 13, 2026).

[3] Streamlit Inc., “Streamlit Community Cloud,” *Streamlit Documentation*. [Online]. Available:
https://docs.streamlit.io/deploy/streamlit-community-cloud (accessed Dec. 13, 2026).  *(open this link once to confirm it resolves)*

[4] Plotly Technologies Inc., “Plotly Python Graphing Library,” *Plotly*. [Online]. Available:
https://plotly.com/python/ (accessed Dec. 13, 2026).

[5] W3C, “Web Content Accessibility Guidelines (WCAG) 2.1, Success Criterion 1.4.3 Contrast (Minimum),”
W3C Recommendation, Jun. 5, 2018. [Online]. Available: https://www.w3.org/TR/WCAG21/#contrast-minimum (accessed Dec. 13, 2026).

[6] Saudi Electricity Company, “Distribution Planning Standard DPS-03: Design guideline of overhead line low voltage network
to supply customers,” Rev. 02, Sep. 2015, Table 1 (steady-state service voltage, 400/230 V: −5 % / +5 %).
*The copy I found was a third-party upload; replace with SEC's own copy if you can obtain it, or cite it as “as reproduced at” the URL you used.*

## 7. SHA256SUMS.txt (current content of outputs/SHA256SUMS.txt)

```
b31814f52af9c86c9401a0edbf5a31edac106c8028a6d6d0304fc99292bf00d6  results_summary.json
128568b2673616506208bc550a8be42fa8be44b7344d85b9e12f4d98901149dd  scenario_comparison.csv
c36e62e84a891fa1fbd451ba1b9a749c0323dc1760f377346fe0c59a5aa93f55  hourly_dispatch_ai.csv
42569e0cc1dc3ca1f9f45546ddc2847666ac37f07457efecdfabe534a7db4205  benchmark_30_trials.csv
```

**Match against Yacine's commit e24eb26 (checked):** all four files are content-identical. `results_summary.json` matches
byte-for-byte. The other three differ in raw bytes only because e24eb26 stores them with Windows (CRLF) line endings;
after converting CRLF→LF their SHA-256 values equal the four lines above exactly.
Raw SHA-256 of the CRLF files in e24eb26, for the record:
scenario_comparison.csv `3a57876e…2110e10` · hourly_dispatch_ai.csv `dd49c8c6…4072af7` · benchmark_30_trials.csv `e427e4d4…03b2ec`.

## 8. Repository state
- `requirements.txt` (root and `dashboard_streamlit/`): `streamlit==1.68.0`, `plotly==7.2.0`; README states Python 3.12.10.
- Neither README nor requirements mention `outputs/commercial/`. (The folder itself still exists in the repository —
  see the hand-over notes.)
