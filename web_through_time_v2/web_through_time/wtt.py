"""Shared helpers: data loading, theme, prevalence/lag math, evidence badges."""
import numpy as np, pandas as pd, plotly.express as px, plotly.graph_objects as go, streamlit as st
from data_gen import DATA, generate, PERIODS, TIER, LABEL, CURVES
INK,PAPER,GLB,MN,GOLD,GRAY = "#ece8dd","#0e0e10","#7aa7ff","#ff6b4a","#ffd166","#9a968c"
COL = {"Global":GLB,"Mongolia":MN}
FLAGS = list(LABEL)
SAMPLE_NOTE = "Sample data is **simulated** for demonstration. Replace `data/*.csv` with real Wayback pipeline output."

CSS = """<style>
@import url('https://fonts.googleapis.com/css2?family=Oswald:wght@500;700&family=Source+Serif+4:wght@400;600&family=IBM+Plex+Mono:wght@400&display=swap');
.stApp{background:#0e0e10;color:#ece8dd;font-family:'Source Serif 4',serif}
#MainMenu,footer{visibility:hidden} header[data-testid="stHeader"]{background:transparent}
.block-container{max-width:980px;padding-top:1.5rem;padding-bottom:6rem}
h1,h2,h3{font-family:'Oswald',sans-serif!important;text-transform:uppercase;letter-spacing:.01em;color:#ece8dd}
.hero{font-family:'Oswald',sans-serif;font-weight:700;text-transform:uppercase;font-size:clamp(3rem,10vw,7rem);line-height:.92;margin:4rem 0 .5rem}
.hero em{color:#ffd166;font-style:normal;display:block;font-size:.55em;margin-top:.4rem}
.byline{font-family:'IBM Plex Mono',monospace;color:#9a968c;font-size:.8rem;margin-bottom:3rem}
.kicker{font-family:'IBM Plex Mono',monospace;color:#ffd166;font-size:.78rem;letter-spacing:.14em;text-transform:uppercase;margin:5rem 0 .4rem}
h2.big{font-family:'Oswald',sans-serif;font-weight:700;text-transform:uppercase;font-size:clamp(2rem,5vw,3.4rem);line-height:1;margin:0 0 1.6rem}
.prose{max-width:640px;margin:0 auto 1.15rem;font-size:1.18rem;line-height:1.65}
.prose b{color:#ffd166;font-weight:600} .prose a{color:#7aa7ff}
.note{font-family:'IBM Plex Mono',monospace;font-size:.78rem;color:#9a968c;line-height:1.5}
.caveat{color:#9a968c;font-style:italic;font-size:.85rem;margin:-.4rem 0 1.6rem}
.badge{display:inline-block;padding:2px 10px;border-radius:99px;font-size:.75rem;color:#fff;font-weight:500}
.stat{border-top:1px solid #2a2a30;padding-top:.6rem}.stat b{font-family:'Oswald',sans-serif;font-size:2rem;display:block}
.stat span{color:#9a968c;font-size:.85rem} .claim{font-family:'Oswald',sans-serif;font-size:1.3rem;margin:0}
.pill{border:1px solid #ffd166;color:#ffd166;border-radius:99px;padding:.1rem .7rem;font-size:.75rem;font-family:'IBM Plex Mono',monospace}
a{color:#7aa7ff}
</style>"""

def nav():
    cols = st.columns(5)
    for col,(path,label) in zip(cols,[("app.py","Story"),("pages/1_Global_Web.py","Global"),("pages/2_Mongolia.py","Mongolia"),("pages/3_Comparison.py","Compare"),("pages/4_Research_and_Data.py","Data")]):
        col.page_link(path, label=label)

def setup(title, sidebar="auto"):
    st.set_page_config(page_title=f"{title} · Web Through Time", page_icon="🕰️", layout="wide", initial_sidebar_state=sidebar)
    st.markdown(CSS, unsafe_allow_html=True); nav()

def show(fig):
    try: st.plotly_chart(fig, width="stretch")
    except TypeError: st.plotly_chart(fig, use_container_width=True)

def table(df, **kw):
    try: st.dataframe(df, width="stretch", **kw)
    except TypeError: st.dataframe(df, use_container_width=True, **kw)

@st.cache_data
def load():
    if not (DATA/"captures_features.csv").exists(): generate()
    return (pd.read_csv(DATA/"websites.csv"), pd.read_csv(DATA/"captures_features.csv"), pd.read_csv(DATA/"milestones.csv"))

def style(fig, h=380, title=None):
    fig.update_layout(template="plotly_dark", height=h, paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)", font=dict(family="IBM Plex Mono, monospace", color=INK, size=12),
        margin=dict(l=10,r=10,t=50 if title else 20,b=10), title=dict(text=title, font=dict(family="Oswald", size=18)) if title else None, legend_title_text="")
    fig.update_xaxes(showgrid=False, zeroline=False); fig.update_yaxes(gridcolor="#2a2a30", zeroline=False)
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
