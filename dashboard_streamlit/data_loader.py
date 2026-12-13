"""data_loader.py - reads and validates the frozen outputs/ files, computes SHA-256 audit. Cached on file mtimes."""
from __future__ import annotations

import csv
import hashlib
import json
import os
from pathlib import Path

import streamlit as st

from physics import HOURLY_COLS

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


