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
    body = "".join(f'<tr><td>{r["h"]:02d}:00</td><td>{r["Load_kW"]:.2f}</td><td>{r["Solar_PV_kW"]:.2f}</td>'
                   f'<td>{r["Grid_Import_kW"]:.2f}</td><td>{r["SOC_pct"]:.1f}</td><td>{action_text(t, CH[i], DS[i])}</td></tr>'
                   for i, r in enumerate(rows))
    ths = "".join("<th>" + c + "</th>" for c in t["pdf_cols"])
    return (f'<!doctype html><html lang="{lang}" dir="{"rtl" if rtl else "ltr"}"><head><meta charset="utf-8"><title>{t["brief_t"]}</title>'
            f'<style>body{{font-family:{FONT};margin:24px;color:#0f172a}}.b{{background:#ecfdf5;border:2px solid #10b981;border-radius:10px;padding:12px}}'
            f'td,th{{border:1px solid #94a3b8;padding:4px 8px}}table{{border-collapse:collapse}}@media print{{body{{margin:8mm}}}}</style></head><body>'
            f'<h2>{t["brief_t"]}</h2><p>{k["now"]} AST · {k["frozen_run"]} · {t["commit"]}: {k["commit"]}</p>'
            f'<div class="b"><b>{t["ban_h"]}</b><br>{ps}; {us} {tail}</div>'
            f'<p>{t["k_bill"]}: <b>{n2(k["bill"])}</b> · {t["k_sav"]}: <b>{k["save_pct"]:.2f}%</b> · {t["k_peak"]}: <b>{n2(k["peak_kw"])}</b> kW · '
            f'{t["k_volt"]}: <b>{MINUS}{k["vp2"]:.2f}%</b> · {k["npass"]}/{k["nchk"]} PASSED</p>'
            f'<table><tr>{ths}</tr>{body}</table>'
            f'<p style="font-size:12px">{t["foot_safe"]}</p></body></html>')


def audit_json(k, ver, audit):
    return json.dumps({"frozen_run": k["frozen_run"], "backend_commit": k["commit"], "checks": ver, "passed": f"{k['npass']}/{k['nchk']}",
                       "files": [{x: a[x] for x in ("file", "bytes", "sha", "st")} for a in audit]}, ensure_ascii=False, indent=2)


def _wrap(text, n):
    import textwrap
    return textwrap.wrap(text, n) or [""]


def brief_pdf(t, rtl, k, rows, CH, DS, ch_s, us_s):
    """One-page A4 PDF. Every Arabic string is shaped on its own short line (never a multi-line paragraph) and every number /
    time range / unit sits in its own pure-LTR cell, so no bidi mixing can occur. Returns bytes, or None if fpdf2/fonts are missing."""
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
    pdf.set_text_color(11, 37, 69)
    pdf.set_font("DV", "B", 15)
    pdf.set_x(L)
    pdf.cell(W, 8, sh(t["pdf_h"]) + ("" if rtl else " — Team 17"), align=al, new_x="LMARGIN", new_y="NEXT")
    pdf.set_text_color(15, 23, 42)

    def para(txt, size=9, n=95, style=""):
        pdf.set_font("DV", style, size)
        for ln in _wrap(txt, n):
            pdf.set_x(L)
            pdf.cell(W, 4.6, sh(ln), align=al, new_x="LMARGIN", new_y="NEXT")

    def row(label, value, fill=None, bold_=False):
        """label (translated, pure text) on the reading side, value (pure LTR) on the other."""
        lw = 100
        vw = W - lw
        if fill:
            pdf.set_fill_color(*fill)
        pdf.set_x(L)
        cells = [(vw, value, "L" if rtl else "L", True), (lw, sh(label), "R", False)] if rtl else [(lw, label, "L", False), (vw, value, "L", True)]
        for w, txt, a_, isv in cells:
            pdf.set_font("DV", "B" if (bold_ or isv) else "", 9.5)
            pdf.cell(w, 5.6, txt, border="B", align=a_, fill=bool(fill))
        pdf.ln(5.6)

    para(t["facility"], 8.5, 70)
    row(t["sb_time"], f'{k["now"]} AST')
    row(t["sb_run"], k["frozen_run"])
    row(t["commit"], k["commit"])
    pdf.ln(1.5)
    f = lambda segs: ", ".join(f"{a:02d}:00–{b % 24:02d}:00" for a, b in segs) or ("—" if True else "")
    pdf.set_font("DV", "B", 9)
    pdf.set_x(L)
    pdf.set_fill_color(236, 253, 245)
    pdf.cell(W, 5.5, sh(t["ban_h"]), align=al, fill=True, new_x="LMARGIN", new_y="NEXT")
    row(t["pdf_charge_l"], f(ch_s), (236, 253, 245))
    row(t["pdf_use_l"], f(us_s), (236, 253, 245))
    row(t["pdf_lim"], f'{k["peak_kw"]:.2f} kW', (236, 253, 245))
    row(t["pdf_amps"], f'{k["cur_a"]:.1f} A / {k["lim"]} A', (236, 253, 245))
    row(t["pdf_margin"], f'{k["mar_a"]:.1f} A ({k["mar_p"]:.2f}%)', (236, 253, 245))
    pdf.ln(2)
    row(t["k_bill"], f'{k["bill"]:.2f} SAR')
    row(t["k_sav"], f'{k["save_pct"]:.2f}% ({k["day_sav"]:.2f} SAR/day)')
    row(t["k_volt"], f'{MINUS}{k["vp2"]:.2f}% ({k["vmin2"]:.2f} V)')
    row(t["pdf_soc"], "5.0%–95.0%")
    row(t["pdf_rte"], f'{k["rte"]:.2f}%')
    row(t["k_speed"], f'{k["bm"]:.1f} ± {k["bsd"]:.1f} ms')
    row(t["pdf_chk"], f'{k["npass"]}/{k["nchk"]} PASSED')
    pdf.ln(2.5)
    cw = [24, 30, 30, 30, 28, 44]
    heads = t["pdf_cols"]
    if rtl:
        cw, heads = cw[::-1], heads[::-1]
    pdf.set_font("DV", "B", 8)
    pdf.set_fill_color(11, 37, 69)
    pdf.set_text_color(255, 255, 255)
    pdf.set_x(L)
    for w, h_ in zip(cw, heads):
        pdf.cell(w, 5.4, sh(h_), border=1, fill=True, align="C")
    pdf.ln(5.4)
    pdf.set_text_color(15, 23, 42)
    pdf.set_font("DV", "", 8)
    for i, r in enumerate(rows):
        pdf.set_x(L)
        pdf.set_fill_color(*((236, 253, 245) if CH[i] else ((235, 243, 255) if DS[i] else (255, 255, 255))))
        vals = [f'{r["h"]:02d}:00', f'{r["Load_kW"]:.2f}', f'{r["Solar_PV_kW"]:.2f}', f'{r["Grid_Import_kW"]:.2f}',
                f'{r["SOC_pct"]:.1f}', sh(action_text(t, CH[i], DS[i]))]
        if rtl:
            vals = vals[::-1]
        for w, v in zip(cw, vals):
            pdf.cell(w, 4.6, v, border=1, fill=True, align="C")
        pdf.ln(4.6)
    pdf.ln(2)
    para(t["foot_safe"], 8, 85)
    return bytes(pdf.output())
