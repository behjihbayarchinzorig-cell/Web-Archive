import streamlit as st, plotly.express as px
from wtt import *
setup("Mongolia"); sites, cap, ms = load()
st.title("Mongolia's Digital Journey")
st.markdown("""**Historical essay.** Mongolia's first internet gateway opened in **1996** via DataCom, the first ISP, so no Mongolian site can predate it. Penetration was ~1% in 2000.
The E-Mongolia National Programme (2005) and ICT Vision 2021 (2012) set policy direction; 4G arrived in 2016, and the unified e-Mongolia portal launched in 2020.""")
m = cap[cap.dataset=="Mongolia"]; m, flags = sidebar_filters(m, sites)
t1,t2,t3 = st.tabs(["Digital history","Industries & firsts","Technology adoption"])
with t1:
    mm = ms[ms.dataset=="Mongolia"]
    fig = px.scatter(mm, x="year", y=[0]*len(mm), text="title", hover_data=["description"]); fig.update_traces(marker=dict(symbol="diamond", size=14, color=GOLD), textposition="top center")
    fig.update_yaxes(visible=False, range=[-1,2]); st.plotly_chart(style(fig, 320, "Mongolia's digital milestones"), use_container_width=True)
    caveat("Diamonds are historical events (policy/infrastructure), not captured websites.")
with t2:
    f = m.groupby(["category","domain"]).year.min().reset_index().rename(columns={"year":"first_capture_year"})
    fig = px.strip(f, x="first_capture_year", y="category", hover_name="domain", color_discrete_sequence=[MN]); fig.update_traces(marker=dict(size=11))
    st.plotly_chart(style(fig, 360, "First observed capture, by industry"), use_container_width=True)
    first = f.sort_values("first_capture_year").iloc[0]
    st.markdown(f"**Mongolian firsts (in sample):** earliest captured site — `{first.domain}` ({first.first_capture_year}). First-capture year ≠ founding year.")
    caveat("Websites typically launched before their first archived capture; founding dates are never shown as 'web presence since'.")
with t3:
    pick = st.multiselect("Technologies", flags, default=flags[:4], format_func=LABEL.get)
    if pick:
        p = prevalence(m, pick, "period_id")
        fig = px.line(p, x="period_id", y="pct", color="label", markers=True, category_orders={"period_id":["M1","M2","M3","M4","M5"]}, custom_data=["n_flagged","n_sites"])
        fig.update_traces(hovertemplate="%{y:.0f}% (%{customdata[0]} of %{customdata[1]} sites)"); fig.update_yaxes(range=[0,100], ticksuffix="%")
        st.plotly_chart(style(fig, title="Technology adoption in Mongolian sites"), use_container_width=True)
    caveat("M1/M2 rest on very few sites — treat early-period percentages as hypotheses.")
