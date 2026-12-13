"""physics.py - constants, electrical formulas (feeder voltage drop, breaker current), SEC bands, segments, sandbox maths."""
from __future__ import annotations

import math
from datetime import datetime, timedelta, timezone
from decimal import ROUND_HALF_DOWN, Decimal

# ------------------------------------------------------------------ constants
BACKEND_COMMIT = "e24eb26"                 # frozen backend commit (github.com/Yacine-mostafa/IDP)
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



def riyadh_now():
    return datetime.now(timezone(timedelta(hours=3)))



def dispatch_flags(batt_kw, thr=None):
    """(charging, discharging) flags per hour - the single source for banner, bar chart, CSV, brief and PDF."""
    thr = ACT_KW if thr is None else thr
    return [b < -thr for b in batt_kw], [b > thr for b in batt_kw]


def feeder_profile(grid_kw, pf=0.893, volts=400.0):
    """Per-hour (current A, line voltage V) using the report's feeder model."""
    out = []
    for g in grid_kw:
        i = amps(g, volts, pf)
        out.append((i, volts - drop(i, pf)))
    return out


def soiling_case(pv_kw, grid_kw, tariff, soil_pct, fixed_month_now, volts=400.0, pf=0.893):
    """Sensitivity only: frozen plan held fixed; lost PV (soil_pct of PV) is drawn from the grid."""
    s = soil_pct / 100.0
    g2 = [g + p * s for g, p in zip(grid_kw, pv_kw)]
    energy = sum(g * t for g, t in zip(g2, tariff))
    peak = max(g2)
    a = amps(peak, volts, pf)
    bill = energy + band_fixed(a) / 30.0
    base = sum(g * t for g, t in zip(grid_kw, tariff)) + fixed_month_now / 30.0
    return {"extra_kw": max(g2[i] - grid_kw[i] for i in range(len(g2))), "peak_kw": peak, "amps": a,
            "margin_a": 199 - a, "bill": bill, "delta": bill - base}
