import numpy as np, pandas as pd, streamlit as st, plotly.graph_objects as go
from wtt import *
setup("Story", sidebar="collapsed"); sites, cap, ms = load()
G, M = cap[cap.dataset=="Global"], cap[cap.dataset=="Mongolia"]

def P(t): st.markdown(f"<div class='prose'>{t}</div>", unsafe_allow_html=True)
def NOTE(t): st.markdown(f"<div class='prose note'>{t}</div>", unsafe_allow_html=True)
def H(kicker, title): st.markdown(f"<div class='kicker'>{kicker}</div><h2 class='big'>{title}</h2>", unsafe_allow_html=True)

def lines(df, flags, colors, events=(), h=420):
    p = prevalence(df, flags, "year"); fig = go.Figure()
    for f,c in zip(flags, colors):
        q = p[p.flag==f].set_index("year").reindex(range(1996, 2027)).reset_index()          # gaps stay gaps
        v = q.dropna(subset=["pct"])
        fig.add_scatter(x=q.year, y=q.pct, mode="lines", line=dict(color=c, width=3.5), showlegend=False, customdata=q[["n_flagged","n_sites"]],
            hovertemplate=LABEL[f]+" %{x}: %{y:.0f}% (%{customdata[0]:.0f} of %{customdata[1]:.0f} sites)<extra></extra>")
        fig.add_annotation(x=v.year.iloc[-1], y=v.pct.iloc[-1], text=LABEL[f], showarrow=False, xanchor="left", xshift=8, font=dict(color=c, size=13))
    for i,(x,t) in enumerate(events):
        fig.add_vline(x=x, line_dash="dot", line_color=GRAY)
        fig.add_annotation(x=x, y=100-i*9, text=t, showarrow=False, xanchor="right", xshift=-5, font=dict(color=GRAY, size=11))
    fig.update_yaxes(range=[0,104], ticksuffix="%"); fig.update_xaxes(range=[1996,2034], tickvals=list(range(2000,2027,5)))
    return style(fig, h)

# ---------- HERO ----------
st.markdown("<div class='hero'>How the web<br>grew up<em>…and how Mongolia joined it</em></div>", unsafe_allow_html=True)
st.markdown("<div class='byline'>BY [YOUR NAME] · WITH [TEAMMATES] · <span class='pill'>PROTOTYPE · SIMULATED DATA</span></div>", unsafe_allow_html=True)

pp = prevalence(G, FLAGS, "year").pivot(index="label", columns="year", values="pct")
fig = go.Figure(go.Heatmap(z=pp.values, x=pp.columns, y=pp.index, xgap=3, ygap=3, showscale=False, colorscale=[[0,"#1a1a1e"],[1,GOLD]],
      hovertemplate="%{y}, %{x}: %{z:.0f}% of sampled sites<extra></extra>"))
fig.update_yaxes(autorange="reversed", showgrid=False, tickfont=dict(size=10)); show(style(fig, 300))
caveat("Each square is one technology in one year. Brighter means more of our sampled global sites showed it. Dark gaps are years with no data.")

P("In 1996, Mongolia opened its first internet gateway through DataCom, the country's first ISP. That same year, the Internet Archive began saving the web, one page at a time.")
P("Those snapshots let us do something unusual: <b>watch a medium change shape</b>. Pages built from tables and Flash gave way to phones, grids and web fonts. And on the other side of the world, a country with almost no internet users in 1995 started building its own web.")
P(f"We tracked <b>{len(cap):,} captures</b> from <b>{len(sites)} websites</b> — {len(G.domain.unique())} global, {len(M.domain.unique())} Mongolian — and asked one question: <b>when did each of them catch up?</b>")

# ---------- 1 ----------
H("Chapter 1 · The global web", "The table era ends")
P("Early web pages were laid out with HTML tables, and many leaned on plugins like Flash to do anything lively. Both were quietly retired as browsers matured.")
show(lines(G, ["table_layout","flash_embed"], [GOLD, MN], events=[(2020,"Flash end-of-life")]))
caveat("Share of sampled global sites with evidence of the feature, by year. Detection is heuristic (probable, not certain).")

# ---------- 2 ----------
H("Chapter 2 · Then came the phone", "Everything became responsive")
P("After smartphones arrived, sites had to fit any screen. First came the viewport tag, then flexbox, then grid. Web fonts followed as design stopped being limited to what a visitor's computer already had.")
show(lines(G, ["has_viewport_meta","uses_flexbox","uses_grid","uses_webfonts"], [GLB, "#8be28b", "#d58bff", GOLD], events=[(2007,"iPhone"),(2010,"“Responsive web design”")]))
caveat("Same measure as above. In our sample of global sites only; the sample is not the whole internet.")

# ---------- 3 ----------
H("Chapter 3 · Meanwhile, in Ulaanbaatar", "A country joins the web")
P("No Mongolian website can predate 1996. Policy followed the technology: the <b>E-Mongolia National Programme</b> in 2005, <b>ICT Vision 2021</b> in 2012, 4G in 2016 and a single e-Mongolia portal in 2020.")
P("But before we compare anything, an honest look at what the archive actually holds. Websites exist long before anyone saves them.")
yrs = list(range(1996, 2027)); sm = sites[sites.dataset=="Mongolia"]
launched = [int((sm.founded_year<=y).sum()) for y in yrs]; captured = M.groupby("year").domain.nunique().reindex(yrs).fillna(0).tolist()
fig = go.Figure(); fig.add_bar(x=yrs, y=captured, name="Sites with a capture", marker_color=MN)
fig.add_scatter(x=yrs, y=launched, name="Sites launched (documented)", mode="lines", line=dict(color=GOLD, width=3, shape="hv"))
fig.update_layout(legend=dict(orientation="h", y=1.12)); show(style(fig, 360))
caveat("The gap between line and bars is history we cannot see. Missing years are gaps, never filled in — and founding dates are not 'web presence since'.")

# ---------- 4 ----------
H("Chapter 4 · The gap", "How far behind was Mongolia?")
rising = ["has_viewport_meta","uses_flexbox","uses_grid","uses_webfonts","has_search","has_login"]
@st.cache_data
def crossings(thr): return [(f, crossing_year(G,f,thr), crossing_year(M,f,thr)) for f in rising]
thr = 60; cr = [c for c in crossings(thr) if not (np.isnan(c[1]) or np.isnan(c[2]))]
cr.sort(key=lambda c: c[2]-c[1])
fig = go.Figure()
for f,g,m in cr:
    fig.add_scatter(x=[g,m], y=[LABEL[f]]*2, mode="lines", line=dict(color=GRAY, width=3), showlegend=False, hoverinfo="skip")
    fig.add_annotation(x=(g+m)/2, y=LABEL[f], text=f"{m-g:+.0f} yrs", yshift=14, showarrow=False, font=dict(color=INK, size=12))
fig.add_scatter(x=[c[1] for c in cr], y=[LABEL[c[0]] for c in cr], mode="markers", name="Global", marker=dict(color=GLB, size=15))
fig.add_scatter(x=[c[2] for c in cr], y=[LABEL[c[0]] for c in cr], mode="markers", name="Mongolia", marker=dict(color=MN, size=15))
fig.update_layout(legend=dict(orientation="h", y=1.12)); fig.update_xaxes(range=[1996,2027]); show(style(fig, 360))
if cr:
    top = cr[-1]; P(f"We measured the first year each technology reached <b>{thr}% of sampled sites</b>. The widest gap was <b>{LABEL[top[0]].lower()}</b>: global sites got there around {top[1]:.0f}, Mongolian sites around {top[2]:.0f}.")
P("Some technologies arrived on schedule; others lagged by years. The <a href='Comparison' target='_self'>Compare</a> page adds bootstrap intervals and evidence badges for every technology.")

# ---------- 5 ----------
H("Chapter 5 · What this can't tell you", "Read the data carefully")
P("A sample of a few dozen sites is not the internet. Archive coverage is opportunistic, heavily scripted pages are under-captured, and our detectors are heuristics. Curves show <b>when</b> things changed — never <b>why</b>.")
P("Everything on this site that comes from this prototype is <b>simulated</b>: it exists to show the design and method, and will be replaced by real Wayback captures.")

# ---------- explore ----------
H("Your turn", "Explore the data")
c = st.columns(4)
for col,(path,label) in zip(c,[("pages/1_Global_Web.py","Global web →"),("pages/2_Mongolia.py","Mongolia →"),("pages/3_Comparison.py","Comparison →"),("pages/4_Research_and_Data.py","Data & methods →")]): col.page_link(path, label=label)

# ---------- methods ----------
H("Methods & Notes", "How we built it")
NOTE("Sources: Internet Archive Wayback Machine (CDX API) captures of a registry of 30 global and 23 Mongolian domains. Captures are digest-collapsed, one sampled per site per year, fetched with the <code>id_</code> raw-resource suffix to avoid toolbar injection. Features are parsed from HTML/CSS (confirmed, tier C) or detected by signatures (heuristic, tier H). Periods: global G1–G5 and Mongolia-specific M1–M5. Lag = first year a 3-year rolling prevalence crosses the threshold (Mongolia minus Global), with bootstrap intervals over resampled sites.")
NOTE("Founding date ≠ first capture. Missing = gap. Denominators appear in every tooltip.")
st.markdown("### Further reading")
NOTE("· <a href='https://github.com/internetarchive/wayback/tree/master/wayback-cdx-server'>Wayback CDX server documentation</a><br>· <a href='https://pudding.cool/2021/10/lenna/'>“Can Data Die?” — The Pudding</a> (the layout inspiration for this essay)")
NOTE("Design inspired by the scroll-essay format of The Pudding. This is a class project and is not affiliated with them.")
