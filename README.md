# Team 17 — Digital Twin Smart Microgrid EMS (Dashboard)

Read-only decision-support dashboard for a Riyadh industrial plant (150 kWp PV, 500 kWh battery, SEC tariff).

- **Live dashboard:** https://idpproject.streamlit.app/  (add `?lang=ar` for Arabic)
- **Backend / frozen outputs:** https://github.com/Yacine-mostafa/IDP (commit `e24eb26`)
- **Environment:** Python 3.12.10 · Streamlit 1.68.0 · Plotly 7.2.0 (exact versions in `requirements.txt`)
- **Run locally** (from the repository root):

  ```bash
  pip install -r requirements.txt
  streamlit run dashboard_streamlit/app.py
  ```

## What the dashboard does

Three tabs (English / Arabic):

1. **Operator View** — action banner, six KPI cards, 24-hour telemetry, breaker-margin gauge, 24-hour chart with
   hour selector, live hourly physics X-Ray and alerts.
2. **Engineering & Margin Lab** — financial waterfall, S0 / S1 / S2 comparison table and bar charts,
   power-factor / unbalance sandbox, CO2 estimate.
3. **Verification, Audit & Exports** — 7/7 automated checks, requirements R1–R6, SHA-256 integrity audit,
   downloads (24 h CSV, Daily Action Brief, audit JSON).

## Data and integrity

The dashboard only reads `outputs/` (`hourly_dispatch_ai.csv`, `results_summary.json`, `scenario_comparison.csv`,
`benchmark_30_trials.csv`). Nothing is recomputed except feeder voltage drop and the what-if sandbox. No file in
`outputs/` is edited by the dashboard.

`outputs/SHA256SUMS.txt` is the reference hash list for the integrity audit. The hashes are of the frozen files with
**line endings normalised to LF** (the backend repository stores three of the CSVs with CRLF; the content is identical).
The audit accepts either the raw or the LF-normalised bytes.

Display rule: an hour is shown as *Charge* / *Discharge* only when the battery power is above 0.5 kW; smaller values
are shown as *Idle* in the banner, the hourly bar, the CSV export and the brief.

The CO2 card uses an assumed 0.60 kg/kWh grid factor (illustration only, not part of the frozen outputs).

Team: Mohanad Abdelrahman (EE), Yacine Elkekli (SE), Ridha Alfallani (SE).
