import streamlit as st, plotly.express as px
from wtt import *
setup("Global Web"); sites, cap, ms = load()
st.title("The Global Web"); st.write("**What we found, in one paragraph:** pages grew heavier and more interactive each period, table layouts and Flash faded, and responsive CSS arrived around 2012–2016.")
g = cap[cap.dataset=="Global"]; g, flags = sidebar_filters(g, sites)
t1,t2,t3,t4,t5 = st.tabs(["Timeline","Technology","Design patterns","Complexity","Sample"])
with t1:
    m = ms[ms.dataset=="Global"]; table(m[["year","title","description"]], hide_index=True)
with t2:
    pick = st.multiselect("Technologies", flags, default=flags[:4], format_func=LABEL.get)
    p = prevalence(g, pick, "period_id") if pick else None
    if p is not None:
        fig = px.line(p, x="period_id", y="pct", color="label", markers=True, category_orders={"period_id":["G1","G2","G3","G4","G5"]}, custom_data=["n_flagged","n_sites"])
        fig.update_traces(hovertemplate="%{y:.0f}% (%{customdata[0]} of %{customdata[1]} sites)")
        fig.update_yaxes(range=[0,100], ticksuffix="%", title="% of sampled sites"); fig.update_xaxes(title="")
        show(style(fig, title="Technology adoption across the sampled web"))
    caveat("In our sample of N sites; H-tier features are heuristic detections (probable, not certain).")
with t3:
    p = prevalence(g, flags, "period_id"); piv = p.pivot(index="label", columns="period_id", values="pct"); n = p.pivot(index="label", columns="period_id", values="n_sites")
    fig = px.imshow(piv, color_continuous_scale=["#26262b", GLB], zmin=0, zmax=100, aspect="auto", text_auto=".0f")
    show(style(fig, 420, "Design pattern prevalence by period (%)"))
    caveat("Cell value = % of sites; sites per period: " + ", ".join(f"{k}={v}" for k,v in n.iloc[0].items()))
with t4:
    metric = st.selectbox("Metric", ["content_length_kb","n_scripts","n_images","n_links","n_headings"]); logy = st.checkbox("Log scale")
    fig = px.box(g, x="period_id", y=metric, category_orders={"period_id":["G1","G2","G3","G4","G5"]}, color_discrete_sequence=[GLB])
    if logy: fig.update_yaxes(type="log")
    show(style(fig, title="Page complexity over time"))
    st.progress(float(g.extraction_completeness.mean()), text=f"Mean extraction completeness: {g.extraction_completeness.mean():.0%} — JS-heavy captures bias complexity downward.")
with t5:
    s = g.groupby(["period_id","category"]).domain.nunique().reset_index(name="domains")
    show(style(px.bar(s, x="period_id", y="domains", color="category", color_discrete_sequence=px.colors.qualitative.Safe), title="Composition of the sample"))
    caveat("Describes the sample only.")
