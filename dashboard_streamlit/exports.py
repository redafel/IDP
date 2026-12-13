"""exports.py - CSV, printable HTML brief, verification-audit JSON and the one-page native PDF shift brief."""
from __future__ import annotations

import json
from pathlib import Path

from i18n import FONT, MINUS, n2

FONT_DIR = Path(__file__).resolve().parent / "assets" / "fonts"


def action_text(t, c, d):
    return t["st_charge"] if c else (t["st_use"] if d else t["st_idle"])


def csv_text(rows, CH, DS):
    head = ["Hour", "Load_kW", "Solar_PV_kW", "Battery_kW_pos_discharge", "SOC_pct", "Grid_Import_kW", "Tariff_SAR_kWh", "Action"]
    lines = [",".join(head)]
    for i, r in enumerate(rows):
        act = "Charge" if CH[i] else ("Discharge" if DS[i] else "Idle")
        lines.append(",".join([f"{r['h']:02d}:00"] + [f"{r[c]:g}" for c in head[1:7]] + [act]))
    return "\n".join(lines) + "\n"


def _plan(t, ch_s, us_s):
    f = lambda segs: ", ".join(f"{a:02d}:00-{b % 24:02d}:00" for a, b in segs)
    return (t["ban_charge"].format(s=f(ch_s)) if ch_s else t["ban_nocharge"],
            t["ban_use"].format(s=f(us_s)) if us_s else t["ban_nouse"])


def brief_html(t, lang, rtl, k, rows, CH, DS, ch_s, us_s):
    ps, us = _plan(t, ch_s, us_s)
    tail = t["ban_tail"].format(kw=n2(k["peak_kw"]), a=f"{k['cur_a']:.1f}", m=f"{k['mar_a']:.1f}", mp=f"{k['mar_p']:.2f}%", lim=k["lim"])
    body = "".join(f'<tr><td>{r["h"]:02d}:00</td><td>{r["Load_kW"]:.1f}</td><td>{r["Solar_PV_kW"]:.1f}</td>'
                   f'<td>{r["Grid_Import_kW"]:.1f}</td><td>{r["SOC_pct"]:.1f}</td><td>{action_text(t, CH[i], DS[i])}</td></tr>'
                   for i, r in enumerate(rows))
    return (f'<!doctype html><html lang="{lang}" dir="{"rtl" if rtl else "ltr"}"><head><meta charset="utf-8"><title>{t["brief_t"]}</title>'
            f'<style>body{{font-family:{FONT};margin:24px;color:#0f172a}}.b{{background:#ecfdf5;border:2px solid #10b981;border-radius:10px;padding:12px}}'
            f'td,th{{border:1px solid #94a3b8;padding:4px 8px}}table{{border-collapse:collapse}}@media print{{body{{margin:8mm}}}}</style></head><body>'
            f'<h2>{t["brief_t"]}</h2><p>{k["now"]} AST · {k["frozen_run"]} · {t["commit"]}: {k["commit"]}</p>'
            f'<div class="b"><b>{t["ban_h"]}</b><br>{ps}; {us} {tail}</div>'
            f'<p>{t["k_bill"]}: <b>{n2(k["bill"])}</b> · {t["k_sav"]}: <b>{k["save_pct"]:.2f}%</b> · {t["k_peak"]}: <b>{n2(k["peak_kw"])}</b> kW · '
            f'{t["k_volt"]}: <b>{MINUS}{k["vp2"]:.2f}%</b> · {k["npass"]}/{k["nchk"]} PASSED</p>'
            f'<table><tr><th>Hour</th><th>kW load</th><th>PV</th><th>Grid</th><th>SOC %</th><th>Action</th></tr>{body}</table>'
            f'<p style="font-size:12px">{t["foot_safe"]}</p></body></html>')


def audit_json(k, ver, audit):
    return json.dumps({"frozen_run": k["frozen_run"], "backend_commit": k["commit"], "checks": ver, "passed": f"{k['npass']}/{k['nchk']}",
                       "files": [{x: a[x] for x in ("file", "bytes", "sha", "st")} for a in audit]}, ensure_ascii=False, indent=2)


def brief_pdf(t, rtl, k, rows, CH, DS, ch_s, us_s):
    """One-page A4 PDF. Returns bytes, or None when fpdf2 / fonts are unavailable (the HTML brief stays as fallback)."""
    try:
        from fpdf import FPDF
        if rtl:
            import arabic_reshaper
            from bidi.algorithm import get_display
        regular, bold = FONT_DIR / "DejaVuSans.ttf", FONT_DIR / "DejaVuSans-Bold.ttf"
        if not (regular.exists() and bold.exists()):
            return None
    except Exception:
        return None
    sh = (lambda s: get_display(arabic_reshaper.reshape(s))) if rtl else (lambda s: s)
    pdf = FPDF(orientation="P", unit="mm", format="A4")
    pdf.set_auto_page_break(False)
    pdf.add_page()
    pdf.add_font("DV", "", str(regular))
    pdf.add_font("DV", "B", str(bold))
    L, W = 12, 186
    al = "R" if rtl else "L"

    def line(txt, size=10, style="", h=5.5, fill=None):
        pdf.set_font("DV", style, size)
        if fill:
            pdf.set_fill_color(*fill)
        pdf.set_x(L)
        pdf.multi_cell(W, h, sh(txt), align=al, fill=bool(fill), new_x="LMARGIN", new_y="NEXT")

    pdf.set_text_color(11, 37, 69)
    line("Team 17 — " + t["pdf_h"] if not rtl else t["pdf_h"] + " — الفريق 17", 15, "B", 8)
    pdf.set_text_color(15, 23, 42)
    line(f'{t["facility"]}', 8.5)
    line(f'{k["now"]} AST   |   {t["sb_run"]}: {k["frozen_run"]}   |   {t["commit"]}: {k["commit"]}', 8.5)
    pdf.ln(1.5)
    ps, us = _plan(t, ch_s, us_s)
    tail = t["ban_tail"].format(kw=n2(k["peak_kw"]), a=f"{k['cur_a']:.1f}", m=f"{k['mar_a']:.1f}", mp=f"{k['mar_p']:.2f}%", lim=k["lim"])
    line(t["ban_h"], 9, "B", 5, fill=(236, 253, 245))
    line(f"{ps}; {us} {tail}", 10.5, "", 5.8, fill=(236, 253, 245))
    pdf.ln(2)
    kp = [(t["k_bill"], f'{n2(k["bill"])} SAR'), (t["k_sav"], f'{k["save_pct"]:.2f}%  ({n2(k["day_sav"])} SAR/day)'),
          (t["k_peak"], f'{n2(k["peak_kw"])} kW · {k["cur_a"]:.1f} A / {k["lim"]} A ({k["mar_a"]:.1f} A, {k["mar_p"]:.2f}%)'),
          (t["k_volt"], f'{MINUS}{k["vp2"]:.2f}%  (V_min {k["vmin2"]:.2f} V)'),
          (t["k_batt"], f'5%–95%  ·  RTE {k["rte"]:.2f}%'), (t["k_speed"], f'{k["bm"]:.1f} ± {k["bsd"]:.1f} ms'),
          (t["chk_h"], f'{k["npass"]}/{k["nchk"]} PASSED')]
    for a, b in kp:
        line(f"{a}:  {b}", 9.5, "", 5)
    pdf.ln(2)
    cw = [24, 28, 28, 28, 28, 50]
    heads = ["Hour", "Load kW", "PV kW", "Grid kW", "SOC %", "Action"]
    pdf.set_font("DV", "B", 8)
    pdf.set_fill_color(11, 37, 69)
    pdf.set_text_color(255, 255, 255)
    pdf.set_x(L)
    for w, h_ in zip(cw, heads):
        pdf.cell(w, 5, h_, border=1, fill=True, align="C")
    pdf.ln(5)
    pdf.set_text_color(15, 23, 42)
    pdf.set_font("DV", "", 8)
    for i, r in enumerate(rows):
        pdf.set_x(L)
        if CH[i] or DS[i]:
            pdf.set_fill_color(236, 253, 245) if CH[i] else pdf.set_fill_color(235, 243, 255)
        else:
            pdf.set_fill_color(255, 255, 255)
        vals = [f'{r["h"]:02d}:00', f'{r["Load_kW"]:.1f}', f'{r["Solar_PV_kW"]:.1f}', f'{r["Grid_Import_kW"]:.1f}', f'{r["SOC_pct"]:.1f}',
                sh(action_text(t, CH[i], DS[i]))]
        for w, v in zip(cw, vals):
            pdf.cell(w, 4.6, v, border=1, fill=True, align="C")
        pdf.ln(4.6)
    pdf.ln(2)
    line(t["foot_safe"], 8, "", 4)
    return bytes(pdf.output())
