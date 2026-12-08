import streamlit as st, plotly.graph_objects as go
from wtt import *
setup("Home"); sites, cap, ms = load()

st.markdown("<p style='letter-spacing:.12em;color:#5C6470;font-size:.8rem'>A RESEARCH OBSERVATORY BUILT ON ARCHIVED WEBSITES</p>", unsafe_allow_html=True)
st.title("How the web grew up — and how Mongolia joined it.")
st.write("We track design and technology features across a sample of websites from 1996 to 2026, comparing the global web with Mongolia's digital journey. "
         "Use the pages in the sidebar to explore each chapter.")
st.info(SAMPLE_NOTE)

c = st.columns(4)
for col,(v,l) in zip(c,[(sites.shape[0],"domains in registry"),(len(cap),"captures analysed"),(cap.period_id.nunique(),"periods covered"),(len(FLAGS),"features tracked")]):
    col.markdown(f"<div class='stat'><b>{v:,}</b><span>{l}</span></div>", unsafe_allow_html=True)

st.markdown("## Two chapters")
a,b = st.columns(2)
a.markdown("### The Global Web, 1996→2026"); a.write("From table layouts and Flash to responsive grids and web fonts — how pages became applications.")
b.markdown("### Mongolia's Digital Journey"); b.write("From the 1996 gateway to the e-Mongolia portal — and how adoption lagged or kept pace with the world.")

st.markdown("## Featured finding")
st.markdown("<p class='claim'>In our sample, responsive viewport tags reached majority adoption later in Mongolian sites than in global ones.</p>", unsafe_allow_html=True)
p = prevalence(cap, ["has_viewport_meta"], "year"); d = prevalence(cap.assign(k=cap.dataset), ["has_viewport_meta"], "year")
fig = go.Figure()
for ds in ["Global","Mongolia"]:
    q = prevalence(cap[cap.dataset==ds], ["has_viewport_meta"], "year")
    fig.add_scatter(x=q.year, y=q.pct, name=ds, mode="lines+markers", line=dict(color=COL[ds]), customdata=q[["n_flagged","n_sites"]],
        hovertemplate="%{y:.0f}% (%{customdata[0]} of %{customdata[1]} sampled sites)<extra>"+ds+"</extra>")
fig.update_yaxes(range=[0,100], ticksuffix="%"); st.plotly_chart(style(fig), use_container_width=True)
pt, ci = lag_estimate(cap, "has_viewport_meta")
st.markdown(f"Estimated lag: **{pt:.0f} years** (90% bootstrap interval {ci[0]:.1f}–{ci[1]:.1f}) {badge(cap[cap.dataset=='Mongolia'].domain.nunique(), pt*10)}", unsafe_allow_html=True)
caveat("In our sample of sites only; the sample is not the internet. Lag = year each curve first crosses 60% (3-year rolling).")

st.markdown("## Timeline preview")
fig = go.Figure()
for ds,y in (("Global",1),("Mongolia",0)):
    m = ms[ms.dataset==ds]
    fig.add_scatter(x=m.year, y=[y]*len(m), mode="markers+text", text=m.title.str.slice(0,22), textposition="top center" if y else "bottom center",
        marker=dict(symbol="diamond", size=13, color=GOLD), name=ds, hovertext=m.title+": "+m.description, hoverinfo="text")
fig.update_yaxes(visible=False, range=[-1,2]); st.plotly_chart(style(fig, 300), use_container_width=True)
caveat("Diamonds are documented historical events, not observed captures.")
