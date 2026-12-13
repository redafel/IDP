"""Six automated checks for the Team 17 dashboard (run: pytest -v from the repository root)."""
import hashlib
import shutil
from pathlib import Path

import pytest

import charts
import i18n
from data_loader import DataError, load_all
from physics import dispatch_flags, kw_for_amps, segments, volt_report

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "outputs"
NEEDED = ["results_summary.json", "scenario_comparison.csv", "hourly_dispatch_ai.csv", "benchmark_30_trials.csv"]


def test_1_voltage_drop_matches_report():
    """Feeder model reproduces the report: -1.99 % (392.02 V), -3.35 % (386.60 V), -4.63 % (381.47 V)."""
    for kw, pct, vmin in [(121.48, 1.99, 392.02), (203.91, 3.35, 386.60), (282.00, 4.63, 381.47)]:
        _dv, p, v = volt_report(kw)
        assert p == pytest.approx(pct, abs=0.005)
        assert v == pytest.approx(vmin, abs=0.005)


def test_2_breaker_conversion():
    """199 A at 400 V and PF 0.893 equals 123.1 kW (+/- 0.1)."""
    assert kw_for_amps(199, 400.0, 0.893) == pytest.approx(123.1, abs=0.1)


def test_3_banner_hours_match_hourly_bars():
    """Hours named by the green banner (segments) are exactly the hours coloured in the dispatch bar."""
    d = load_all(0, str(OUT))
    CH, DS = dispatch_flags([r["Battery_kW_pos_discharge"] for r in d["rows"]])
    colours = charts.action_colours(CH, DS)
    for flags, colour in ((CH, charts.C_CH), (DS, charts.C_US)):
        from_segments = {h for a, b in segments(flags) for h in range(a, b)}
        from_bars = {h for h, c in enumerate(colours) if c == colour}
        assert from_segments == from_bars


def _lum(hex_):
    c = [int(hex_[i:i + 2], 16) / 255 for i in (1, 3, 5)]
    c = [x / 12.92 if x <= 0.03928 else ((x + 0.055) / 1.055) ** 2.4 for x in c]
    return 0.2126 * c[0] + 0.7152 * c[1] + 0.0722 * c[2]


def _ratio(a, b):
    hi, lo = sorted((_lum(a), _lum(b)), reverse=True)
    return (hi + 0.05) / (lo + 0.05)


def test_4_wcag_aa_contrast():
    """Every text/background pair of the theme reaches WCAG 2.1 AA (>= 4.5:1)."""
    bad = [(n, fg, bg, round(_ratio(fg, bg), 2)) for n, fg, bg in i18n.THEME_PAIRS if _ratio(fg, bg) < 4.5]
    assert not bad, bad


def test_5_frozen_outputs_match_sha256_manifest():
    """The four frozen files hash to the values in outputs/SHA256SUMS.txt (line endings normalised)."""
    ref = {}
    for ln in (OUT / "SHA256SUMS.txt").read_text(encoding="utf-8").splitlines():
        p = ln.split()
        if len(p) >= 2:
            ref[p[-1]] = p[0].lower()
    for n in NEEDED:
        data = (OUT / n).read_bytes().replace(b"\r\n", b"\n")
        assert hashlib.sha256(data).hexdigest() == ref[n], n


def _copy(tmp_path):
    for n in NEEDED:
        shutil.copy(OUT / n, tmp_path / n)
    return tmp_path


def test_6_fail_safe_data_loading(tmp_path):
    """Missing, corrupt or 23-row inputs raise a clear DataError (never an unhandled crash)."""
    d1 = _copy(tmp_path)
    (d1 / "hourly_dispatch_ai.csv").unlink()
    with pytest.raises(DataError, match="not found"):
        load_all(1, str(d1))

    d2 = tmp_path.parent / (tmp_path.name + "_bad_json")
    d2.mkdir()
    _copy(d2)
    (d2 / "results_summary.json").write_text("{ not json", encoding="utf-8")
    with pytest.raises(DataError, match="not valid JSON"):
        load_all(2, str(d2))

    d3 = tmp_path.parent / (tmp_path.name + "_23rows")
    d3.mkdir()
    _copy(d3)
    lines = (OUT / "hourly_dispatch_ai.csv").read_text(encoding="utf-8").splitlines()
    (d3 / "hourly_dispatch_ai.csv").write_text("\n".join(lines[:-1]) + "\n", encoding="utf-8")
    with pytest.raises(DataError, match="expected 24 rows"):
        load_all(3, str(d3))


def _pdf_inputs():
    import exports
    d = load_all(0, str(OUT))
    rows, S = d["rows"], d["summ"]
    CH, DS = dispatch_flags([r["Battery_kW_pos_discharge"] for r in rows])
    bm = S["breaker_margin"]
    _dv, vp, vm = volt_report(bm["ai_peak_kw"])
    K = dict(now="13 Dec 2026 12:00", frozen_run="11 Dec 2026, 22:19", commit="e24eb26", peak_kw=bm["ai_peak_kw"], cur_a=bm["ai_required_amps"],
             mar_a=bm["margin_amps"], mar_p=bm["margin_pct"], lim=199, bill=S["scenarios"]["ai_digital_twin"]["total_bill"],
             save_pct=S["comparison_ai_vs_baseline_S2_vs_S0"]["bill_reduction_pct"], day_sav=S["comparison_ai_vs_baseline_S2_vs_S0"]["bill_saving_sar_day"],
             vp2=vp, vmin2=vm, rte=S["battery"]["round_trip_efficiency_pct"], bm=d["bench"]["mean"], bsd=d["bench"]["sd"], npass=7, nchk=7)
    return exports, K, rows, CH, DS, segments(CH), segments(DS)


def test_7_shift_brief_pdf_en_and_ar():
    """The one-page PDF builds in EN and AR, is a valid %PDF, and shows clean numbers (no bidi damage)."""
    import io
    from pypdf import PdfReader
    ex, K, rows, CH, DS, ch, us = _pdf_inputs()
    for lang, rtl in (("en", False), ("ar", True)):
        data = ex.brief_pdf(i18n.T[lang], rtl, K, rows, CH, DS, ch, us)
        assert data and data.startswith(b"%PDF")
        rd = PdfReader(io.BytesIO(data))
        assert len(rd.pages) == 1
        txt = rd.pages[0].extract_text()
        for needle in ("462.90", "121.48", "196.4", "1.99%", "5.0%", "95.0%", "6.7 ± 0.2", "e24eb26", "7/7"):
            assert needle in txt, (lang, needle)
        for bad in ("95-%", "6.7 + 0.2", "08:00-14:00"):
            assert bad not in txt, (lang, bad)
        assert "08:00–12:00" in txt and "14:00–21:00" in txt
    # Arabic table headers are translated (Arabic letters present, English header words absent)
    ar_txt = PdfReader(io.BytesIO(ex.brief_pdf(i18n.T["ar"], True, K, rows, CH, DS, ch, us))).pages[0].extract_text()
    assert any("؀" <= c <= "ۿ" or "ﭐ" <= c <= "﻿" for c in ar_txt)
    assert "Load kW" not in ar_txt and "Action" not in ar_txt


def test_8_i18n_and_zero_forbidden_strings():
    """EN and AR dictionaries have identical keys, and no forbidden wording appears in texts or source files."""
    assert set(i18n.T["en"]) == set(i18n.T["ar"]), set(i18n.T["en"]) ^ set(i18n.T["ar"])
    forbidden = ["timer control", "المؤقّت", "Peak Charge", "Yasin", "Assignment 2", "IEC 60038"]
    blobs = [repr(i18n.T), repr(i18n.REFS)]
    blobs += [p.read_text(encoding="utf-8") for p in (ROOT / "dashboard_streamlit").glob("*.py")]
    blobs.append((ROOT / "README.md").read_text(encoding="utf-8"))
    for b in blobs:
        for f in forbidden:
            assert f not in b, f
