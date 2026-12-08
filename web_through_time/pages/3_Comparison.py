import streamlit as st, plotly.graph_objects as go
from wtt import *
setup("Comparison"); sites, cap, ms = load()
st.title("Global vs Mongolia"); st.write("Global curve (blue) is always shown behind the Mongolian curve (red) on shared axes.")
cap, flags = sidebar_filters(cap, sites)
tab1, tab2 = st.tabs(["Adoption gap","Findings & evidence"])
with tab1:
    f = st.selectbox("Technology", flags, format_func=LABEL.get)
    fig = go.Figure()
    for ds,kind in (("Global","line"),("Mongolia","bar")):
        q = prevalence(cap[cap.dataset==ds], [f], "year")
        if kind=="bar": fig.add_bar(x=q.year, y=q.pct, name=ds, marker_color=MN, opacity=.75, customdata=q[["n_flagged","n_sites"]], hovertemplate="%{y:.0f}% (%{customdata[0]} of %{customdata[1]} sites)")
        else: fig.add_scatter(x=q.year, y=q.pct, name=ds, line=dict(color=GLB, width=3), customdata=q[["n_flagged","n_sites"]], hovertemplate="%{y:.0f}% (%{customdata[0]} of %{customdata[1]} sites)")
    fig.update_yaxes(range=[0,100], ticksuffix="%"); st.plotly_chart(style(fig, title=f"Adoption gap: {LABEL[f]}"), use_container_width=True)
    caveat("Compare with care: sample sizes differ (see hover counts). Gaps in bars are years without captures, not zeros.")
with tab2:
    thr = st.slider("Adoption threshold (%)", 30, 90, 60)
    nm = cap[cap.dataset=="Mongolia"].domain.nunique(); rows = []
    for fl in flags:
        pt, ci = lag_estimate(cap, fl, thr, boots=100)
        rows.append((fl, pt, ci)); 
        if np.isnan(pt): continue
        st.markdown(f"<p class='claim'>{LABEL[fl]}: Mongolian sites crossed {thr}% about <b>{pt:+.0f} years</b> {'after' if pt>0 else 'before'} the global sample.</p>", unsafe_allow_html=True)
        st.markdown(f"{badge(nm, pt*10)} &nbsp; 90% interval: {ci[0]:.1f} to {ci[1]:.1f} years &nbsp; <span style='color:#5C6470'>tier {TIER[fl]}</span>", unsafe_allow_html=True)
        st.write("")
    caveat("Badges come from sample-size and effect-size rules in wtt.badge(); they are never hand-typed. Declining technologies may never cross the threshold.")
