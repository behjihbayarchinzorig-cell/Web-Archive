"""Shared helpers: data loading, theme, prevalence/lag math, evidence badges."""
import numpy as np, pandas as pd, plotly.express as px, plotly.graph_objects as go, streamlit as st
from data_gen import DATA, generate, PERIODS, TIER, LABEL, CURVES
INK,PAPER,GLB,MN,GOLD,GRAY = "#16181D","#FAF9F6","#2E5EAA","#C8372D","#B98A2F","#5C6470"
COL = {"Global":GLB,"Mongolia":MN}
FLAGS = list(LABEL)
SAMPLE_NOTE = "Sample data is **simulated** for demonstration. Replace `data/*.csv` with real Wayback pipeline output."

def setup(title):
    st.set_page_config(page_title=f"{title} · Web Through Time", page_icon="🕰️", layout="wide")
    st.markdown("""<style>
    @import url('https://fonts.googleapis.com/css2?family=Fraunces:wght@600;700&family=IBM+Plex+Sans:wght@400;500&display=swap');
    .stApp{background:#FAF9F6;color:#16181D;font-family:'IBM Plex Sans',sans-serif}
    h1,h2,h3{font-family:'Fraunces',serif!important;color:#16181D}
    h1{font-size:2.6rem!important;line-height:1.15} .block-container{max-width:1120px;padding-top:2.5rem}
    .caveat{color:#5C6470;font-style:italic;font-size:.85rem;margin:-.4rem 0 1.6rem}
    .badge{display:inline-block;padding:2px 10px;border-radius:99px;font-size:.75rem;color:#fff;font-weight:500}
    .stat{border-top:1px solid #E4E1DA;padding-top:.6rem}.stat b{font-family:'Fraunces',serif;font-size:2rem;display:block}
    .stat span{color:#5C6470;font-size:.85rem} .claim{font-family:'Fraunces',serif;font-size:1.25rem;margin:0}
    </style>""", unsafe_allow_html=True)

@st.cache_data
def load():
    if not (DATA/"captures_features.csv").exists(): generate()
    return (pd.read_csv(DATA/"websites.csv"), pd.read_csv(DATA/"captures_features.csv"), pd.read_csv(DATA/"milestones.csv"))

def style(fig, h=380, title=None):
    fig.update_layout(template="simple_white", height=h, paper_bgcolor=PAPER, plot_bgcolor=PAPER, font=dict(family="IBM Plex Sans", color=INK, size=13),
        margin=dict(l=10,r=10,t=50 if title else 20,b=10), title=dict(text=title, font=dict(family="Fraunces", size=18)) if title else None, legend_title_text="")
    fig.update_xaxes(showgrid=False); fig.update_yaxes(gridcolor="#E4E1DA")
    return fig

def caveat(text): st.markdown(f"<p class='caveat'>{text}</p>", unsafe_allow_html=True)

def badge(n, gap=None):
    """Evidence badge from stored rules (never hand-typed)."""
    if n >= 10 and (gap is None or abs(gap) >= 15): c,t = "#3E7C4F","SUPPORTED"
    elif n >= 5: c,t = "#B98A2F","PARTIAL"
    else: c,t = "#8A8F98","HYPOTHESIS"
    return f"<span class='badge' style='background:{c}'>{t}</span>"

def prevalence(df, flags, by):
    """% of sites with evidence of flag, among sites with any capture in the group. Missing groups stay missing."""
    g = df.groupby([by,"domain"])[flags].max().reset_index()
    out = g.groupby(by)[flags].sum().stack().rename("n_flagged").reset_index().rename(columns={"level_1":"flag"})
    n = g.groupby(by).size().rename("n_sites").reset_index()
    out = out.merge(n, on=by); out["pct"] = 100*out.n_flagged/out.n_sites
    out["label"] = out["flag"].map(LABEL); return out

def crossing_year(df, flag, thr):
    p = prevalence(df, [flag], "year").sort_values("year")
    if p.empty: return np.nan
    r = p.set_index("year").pct.reindex(range(int(p.year.min()), 2027)).interpolate().rolling(3, min_periods=1).mean()
    hit = r[r >= thr]; return float(hit.index[0]) if len(hit) else np.nan

def lag_estimate(df, flag, thr=60, boots=150, seed=1):
    rng = np.random.default_rng(seed)
    G, M = df[df.dataset=="Global"], df[df.dataset=="Mongolia"]
    point = crossing_year(M, flag, thr) - crossing_year(G, flag, thr)
    gm = {d:x for d,x in G.groupby("domain")}; mm = {d:x for d,x in M.groupby("domain")}
    vals = []
    for _ in range(boots):
        g = pd.concat([gm[d] for d in rng.choice(list(gm), len(gm))]); m = pd.concat([mm[d] for d in rng.choice(list(mm), len(mm))])
        v = crossing_year(m, flag, thr) - crossing_year(g, flag, thr)
        if not np.isnan(v): vals.append(v)
    ci = (np.percentile(vals,5), np.percentile(vals,95)) if len(vals) > 20 else (np.nan, np.nan)
    return point, ci

def sidebar_filters(df, sites, dataset=None):
    st.sidebar.header("Filters")
    cats = sorted(df.category.unique()); sel = st.sidebar.multiselect("Category", cats, default=cats)
    tier = st.sidebar.radio("Confidence tier", ["C + H (all)","C only (confirmed)"])
    d = df[df.category.isin(sel)]
    flags = [f for f in FLAGS if tier.startswith("C + H") or TIER[f]=="C"]
    st.sidebar.caption(SAMPLE_NOTE); return d, flags
