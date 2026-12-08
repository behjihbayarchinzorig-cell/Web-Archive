# Web Through Time (Streamlit)
```
pip install -r requirements.txt
streamlit run app.py
```
- `data_gen.py` creates SIMULATED data in `data/` on first run (`python data_gen.py` to regenerate).
- To use real data, overwrite `data/websites.csv`, `data/captures_features.csv`, `data/milestones.csv` with the same columns.
- `wtt.py` = theme, prevalence, lag/bootstrap, evidence-badge logic. `pages/` = Global, Mongolia, Comparison, Research & Data.
