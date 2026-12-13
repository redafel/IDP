"""charts.py - every Plotly figure and the live single-line-diagram (SVG) generator. No Streamlit calls here."""
from __future__ import annotations

import plotly.graph_objects as go
from plotly.subplots import make_subplots

from i18n import (C_AMBER_TXT, C_BLUE, C_GREEN_TXT, C_GREY, C_NAVY, C_RED_TXT, C_TEAL, C_TXT, FONT, MINUS, ltr, n0, n2)

C_CH, C_US, C_ID = "#0f766e", "#2f6fd6", "#cbd5e1"


def action_colours(CH, DS):
    """One colour per hour for the Hourly Dispatch Action bar (same flags as the banner)."""
    return [C_CH if c else (C_US if d else C_ID) for c, d in zip(CH, DS)]


def _base(fig, h, t_=30, b=10):
    fig.update_layout(height=h, margin=dict(l=10, r=10, t=t_, b=b), paper_bgcolor="#f8fafc", plot_bgcolor="#ffffff",
                      font=dict(color=C_TXT, family=FONT))
    return fig


def gauge_fig(t, sc0, sc1, cur_a):
    gf = go.Figure()
    top = 480
    for x0, x1, col in [(0, 189, "#bbf7d0"), (189, 199, "#fde68a"), (199, top, "#fecaca")]:
        gf.add_shape(type="rect", x0=x0, x1=x1, y0=0, y1=1, fillcolor=col, line_width=0)
    marks = [(sc0["breaker_amps"], "S0", C_RED_TXT), (sc1["breaker_amps"], "S1", C_AMBER_TXT), (cur_a, "S2", C_GREEN_TXT)]
    gf.add_trace(go.Scatter(x=[m[0] for m in marks], y=[0.5] * 3, mode="markers+text",
                            marker=dict(symbol="diamond", size=15, color=[m[2] for m in marks],
                                        line=dict(color="#0f172a", width=1)),
                            text=[f"{m[1]} {m[0]:.1f} " + t["u_a"] for m in marks], textposition=["top center"] * 3,
                            textfont=dict(color=C_TXT, size=12), hoverinfo="skip", showlegend=False))
    gf.add_vline(x=199, line=dict(color="#0f172a", width=2, dash="dash"))
    gf.update_xaxes(range=[0, top], title=t["gauge_h"], color=C_TXT, tickfont=dict(color=C_TXT), title_font=dict(color=C_TXT))
    gf.update_yaxes(visible=False, range=[0, 1.45])
    gf.update_layout(height=150, margin=dict(l=10, r=10, t=8, b=40), paper_bgcolor="#f8fafc", plot_bgcolor="#f8fafc",
                     font=dict(color=C_TXT, family=FONT))
    return gf


def main24_fig(t, H, LOAD, PV, GAI, GRU, SOC, CH, DS, LIM_KW, HOUR, ACT_KW=0.5):
    fig = make_subplots(rows=3, cols=1, shared_xaxes=True, vertical_spacing=0.09, row_heights=[0.55, 0.28, 0.17],
                        subplot_titles=(t["sp1"], t["sp2"], t["sp3"]))
    hv = "%{x}:00<br>%{y:.1f} " + t["u_kw"] + "<extra>%{fullData.name}</extra>"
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
                             fillcolor="rgba(47,111,214,.12)", hovertemplate="%{x}:00<br>%{y:.1f}%<extra>" + t["soc"] + "</extra>"), 2, 1)
    fig.add_hline(y=5, line=dict(color=C_RED_TXT, width=1, dash="dot"), row=2, col=1)
    fig.add_hline(y=95, line=dict(color=C_RED_TXT, width=1, dash="dot"), row=2, col=1)
    # labelled safety limits (placed just inside the plot, centred, so they never touch the curve ends)
    fig.add_annotation(x=0.5, xref="x2 domain", y=95, yref="y2", xanchor="center", yanchor="bottom", showarrow=False,
                       text=t["ceil"], font=dict(color=C_RED_TXT, size=11), bgcolor="rgba(255,255,255,0.85)")
    fig.add_annotation(x=0.5, xref="x2 domain", y=5, yref="y2", xanchor="center", yanchor="bottom", showarrow=False,
                       text=t["floor"], font=dict(color=C_RED_TXT, size=11), bgcolor="rgba(255,255,255,0.85)")
    act_col = action_colours(CH, DS)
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
    return fig


def waterfall_fig(t, sc0, sc1, sc2, solar_sav, e_diff, f_diff):
    wf = go.Figure(go.Waterfall(
        orientation="v", measure=["absolute", "relative", "total", "relative", "relative", "total"],
        x=[t["wf_s0"], t["wf_sol"], t["wf_s1"], t["wf_ai"], t["wf_brk"], t["wf_s2"]],
        y=[sc0["total_bill"], -solar_sav, 0, -e_diff, -f_diff, 0],
        text=[n2(sc0["total_bill"]), MINUS + n2(solar_sav), n2(sc1["total_bill"]), MINUS + n2(e_diff), MINUS + n2(f_diff), n2(sc2["total_bill"])],
        textposition="outside", textfont=dict(color=C_TXT, size=13), cliponaxis=False,
        increasing=dict(marker=dict(color=C_RED_TXT)), decreasing=dict(marker=dict(color=C_GREEN_TXT)),
        totals=dict(marker=dict(color=C_NAVY)), connector=dict(line=dict(color="#94a3b8")),
        hovertemplate="%{x}<br>%{text} " + t["u_day"] + "<extra></extra>"))
    wf.update_yaxes(range=[0, sc0["total_bill"] * 1.15], tickfont=dict(color=C_TXT), gridcolor="#e2e8f0", automargin=True)
    wf.update_xaxes(tickfont=dict(color=C_TXT, size=11), automargin=True)
    wf.update_layout(height=380, margin=dict(l=10, r=10, t=30, b=10), paper_bgcolor="#f8fafc", plot_bgcolor="#ffffff",
                     font=dict(color=C_TXT, family=FONT), showlegend=False)
    return wf


def bar_fig(ttl, names, vals, cols):
    bf = go.Figure(go.Bar(x=names, y=vals, marker_color=cols, text=[n2(v) for v in vals], textposition="outside",
                          textfont=dict(color=C_TXT, size=13), cliponaxis=False,
                          hovertemplate="%{x}: %{y:.2f}<extra></extra>"))
    bf.update_layout(title=dict(text=ttl, font=dict(color=C_TXT, size=14)), height=330, margin=dict(l=10, r=10, t=70, b=10),
                     paper_bgcolor="#f8fafc", plot_bgcolor="#ffffff", font=dict(color=C_TXT, family=FONT), showlegend=False)
    bf.update_yaxes(range=[0, max(vals) * 1.25], tickfont=dict(color=C_TXT), gridcolor="#e2e8f0", automargin=True)
    bf.update_xaxes(tickfont=dict(color=C_TXT), automargin=True)
    return bf


def vi_fig(t, H, prof, mins, peaks):
    """24-h feeder voltage (top) and current (bottom) for S0/S1/S2.
    prof = {"S0": [(I, V), ...], "S1": ..., "S2": ...}; mins/peaks = report-convention extrema per scenario."""
    fig = make_subplots(rows=2, cols=1, shared_xaxes=True, vertical_spacing=0.12, row_heights=[0.5, 0.5],
                        subplot_titles=(t["vi_v"], t["vi_i"]))
    cols = {"S0": C_GREY, "S1": C_AMBER_TXT, "S2": C_TEAL}
    fig.add_hrect(y0=380, y1=420, fillcolor="rgba(16,185,129,.12)", line_width=0, row=1, col=1)
    fig.add_hline(y=400, line=dict(color="#475569", width=1, dash="dot"), row=1, col=1)
    fig.add_hrect(y0=189, y1=199, fillcolor="rgba(245,158,11,.25)", line_width=0, row=2, col=1)
    fig.add_hline(y=199, line=dict(color=C_RED_TXT, width=2, dash="dash"), row=2, col=1)
    for k in ("S0", "S1", "S2"):
        fig.add_trace(go.Scatter(x=H, y=[p[1] for p in prof[k]], name=k, legendgroup=k, line=dict(color=cols[k], width=3 if k == "S2" else 2),
                                 hovertemplate="%{x}:00<br>%{y:.2f} " + t["u_v"] + "<extra>" + k + "</extra>"), 1, 1)
        fig.add_trace(go.Scatter(x=H, y=[p[0] for p in prof[k]], name=k, legendgroup=k, showlegend=False,
                                 line=dict(color=cols[k], width=3 if k == "S2" else 2),
                                 hovertemplate="%{x}:00<br>%{y:.1f} " + t["u_a"] + "<extra>" + k + "</extra>"), 2, 1)
    fig.add_annotation(x=1, xref="x domain", y=420, yref="y", xanchor="right", yanchor="top", showarrow=False,
                       text=t["vi_band"], font=dict(color=C_GREEN_TXT, size=11), bgcolor="rgba(255,255,255,.85)")
    fig.add_annotation(x=0, xref="x2 domain", y=199, yref="y2", xanchor="left", yanchor="bottom", showarrow=False,
                       text=t["vi_lim"], font=dict(color=C_RED_TXT, size=11), bgcolor="rgba(255,255,255,.85)")
    fig.add_annotation(x=0, xref="x2 domain", y=189, yref="y2", xanchor="left", yanchor="top", showarrow=False,
                       text=t["vi_warn"], font=dict(color=C_AMBER_TXT, size=11), bgcolor="rgba(255,255,255,.85)")
    ex_v = "   ".join(f"{k}: {mins[k]:.2f} {t['u_v']}" for k in ("S0", "S1", "S2"))
    ex_i = "   ".join(f"{k}: {peaks[k]:.1f} {t['u_a']}" for k in ("S0", "S1", "S2"))
    fig.add_annotation(x=1, xref="x domain", y=0, yref="y domain", xanchor="right", yanchor="bottom", showarrow=False,
                       text=f"min  {ex_v}", font=dict(color=C_TXT, size=11), bgcolor="rgba(255,255,255,.9)")
    fig.add_annotation(x=1, xref="x2 domain", y=1, yref="y2 domain", xanchor="right", yanchor="top", showarrow=False,
                       text=f"max  {ex_i}", font=dict(color=C_TXT, size=11), bgcolor="rgba(255,255,255,.9)")
    fig.update_xaxes(tickmode="array", tickvals=list(range(0, 24, 2)), ticktext=[f"{h:02d}:00" for h in range(0, 24, 2)],
                     range=[-0.5, 23.5], tickfont=dict(color=C_TXT), gridcolor="#e2e8f0")
    fig.update_yaxes(tickfont=dict(color=C_TXT), gridcolor="#e2e8f0", automargin=True)
    fig.update_yaxes(range=[370, 425], row=1, col=1)
    fig.update_yaxes(range=[0, 490], row=2, col=1)
    fig.update_annotations(font=dict(color=C_TXT, size=12))
    fig.update_layout(height=560, margin=dict(l=10, r=10, t=70, b=10), paper_bgcolor="#f8fafc", plot_bgcolor="#ffffff",
                      font=dict(color=C_TXT, family=FONT), hovermode="x unified",
                      legend=dict(orientation="h", yanchor="bottom", y=1.08, xanchor="left", x=0, font=dict(color=C_TXT)))
    return fig


def sld_svg(t, hr, pv, grid, batt, soc, load, amps_a, v_ll, dv_pct, rtl=False):
    """Live single-line diagram for one hour. batt > 0 = discharging into the bus. Returns an inline SVG string."""
    W, Hh = 780, 330
    cmax = max(300.0, pv, grid, abs(batt), load)
    th = lambda kw: 2.5 + 11.0 * min(abs(kw) / cmax, 1.0)
    amber = amps_a >= 189
    c_grid = "#b45309" if amber else "#0f766e"
    ids = {"g": "#16784a", "b": "#2f6fd6", "a": "#b45309", "n": "#0f172a", "t": "#0f766e", "x": "#64748b"}
    defs = "".join(f'<marker id="ar{k}" viewBox="0 0 10 10" refX="9" refY="5" markerUnits="userSpaceOnUse" markerWidth="16" markerHeight="16" orient="auto">'
                   f'<path d="M0,0 L10,5 L0,10 z" fill="{c}"/></marker>' for k, c in ids.items())
    def box(x, y, w, h, title, lines, stroke):
        o = f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="8" fill="#ffffff" stroke="{stroke}" stroke-width="2"/>'
        o += f'<text x="{x + w / 2}" y="{y + 20}" text-anchor="middle" font-size="11" font-weight="700" fill="#0f172a">{title}</text>'
        for i, ln in enumerate(lines):
            o += f'<text x="{x + w / 2}" y="{y + 40 + 17 * i}" text-anchor="middle" font-size="13" fill="#0f172a" direction="ltr">{ln}</text>'
        return o
    def arrow(x1, y1, x2, y2, kw, col, key, dashed=False):
        d = ' stroke-dasharray="7 6"' if dashed else ""
        w = 2.5 if dashed else th(kw)
        return (f'<line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" stroke="{col}" stroke-width="{w:.1f}"{d} '
                f'marker-end="url(#ar{key})"/>')
    kwu, au, vu = t["u_kw"], t["u_a"], t["u_v"]
    svg = [f'<svg viewBox="0 0 {W} {Hh}" xmlns="http://www.w3.org/2000/svg" role="img" '
           f'aria-label="{t["sld_h"].format(h=f"{hr:02d}:00")}" style="width:100%;height:auto;background:#ffffff;border:1px solid #cbd5e1;border-radius:10px">',
           f"<defs>{defs}</defs>"]
    # bus
    bx = 390
    svg.append(f'<rect x="{bx - 7}" y="40" width="14" height="250" rx="4" fill="#0b2545"/>')
    svg.append(f'<text x="{bx}" y="30" text-anchor="middle" font-size="12" font-weight="700" fill="#0f172a">{t["sld_bus"]}</text>')
    svg.append(f'<text x="{bx}" y="312" text-anchor="middle" font-size="12" fill="#0f172a" direction="ltr">'
               f'{v_ll:.2f} {vu} ({MINUS}{dv_pct:.2f}%)</text>')
    # PV (left top) -> bus
    svg.append(box(10, 50, 210, 74, t["sld_pv"], [f"{pv:.1f} {kwu}"], "#b45309"))
    svg.append(arrow(220, 87, bx - 9, 87, pv, "#b45309" if pv > 0.05 else "#64748b", "a" if pv > 0.05 else "x", dashed=pv <= 0.05))
    # grid (left bottom) -> bus
    svg.append(box(10, 196, 210, 86, t["sld_grid"], [f"{grid:.2f} {kwu}", f"{amps_a:.1f} {au}"], c_grid))
    svg.append(arrow(220, 239, bx - 9, 239, grid, c_grid, "a" if amber else "t"))
    # battery (right top)
    chg, dis = batt < -0.5, batt > 0.5
    bcol, bkey = ("#16784a", "g") if chg else (("#2f6fd6", "b") if dis else ("#64748b", "x"))
    svg.append(box(560, 50, 210, 86, t["sld_batt"], [f"{abs(batt):.1f} {kwu}", f"SOC {soc:.1f}%"], bcol))
    if dis:
        svg.append(arrow(560, 93, bx + 9, 93, batt, bcol, bkey))
    elif chg:
        svg.append(arrow(bx + 9, 93, 560, 93, batt, bcol, bkey))
    else:
        svg.append(arrow(560, 93, bx + 9, 93, 0, bcol, bkey, dashed=True))
    # load (right bottom) <- bus
    svg.append(box(560, 196, 210, 74, t["sld_load"], [f"{load:.1f} {kwu}"], "#0b2545"))
    svg.append(arrow(bx + 9, 233, 560, 233, load, "#0b2545", "n"))
    svg.append("</svg>")
    return "".join(svg)
