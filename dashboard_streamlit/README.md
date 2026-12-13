# Team 17 — Digital Twin Smart Microgrid EMS (Dashboard)

Read-only decision-support dashboard for a Riyadh industrial plant (150 kWp PV, 500 kWh battery, SEC tariff).

- **Live dashboard:** https://idpproject.streamlit.app/  (add `?lang=ar` for Arabic)
- **Backend / frozen outputs:** https://github.com/Yacine-mostafa/IDP (commit e24eb26)
- **Run locally:** `pip install -r requirements.txt` then `streamlit run app.py`

The dashboard only reads `outputs/` (hourly_dispatch_ai.csv, results_summary.json, scenario_comparison.csv,
benchmark_30_trials.csv). Nothing is recomputed except feeder voltage drop and the what-if sandbox.
`outputs/SHA256SUMS.txt` is the reference hash list used by the integrity audit.
The CO2 card uses an assumed 0.60 kg/kWh factor (illustration only).

Team: Mohanad Abdelrahman (EE), Yacine Elkekli (SE), Ridha Alfallani (SE).
