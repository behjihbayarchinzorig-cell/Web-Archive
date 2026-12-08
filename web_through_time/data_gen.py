"""Generates SIMULATED sample data matching the blueprint schema (websites, captures+features, milestones).
Swap data/*.csv with real pipeline output (Stages 1-6) and the app works unchanged."""
import numpy as np, pandas as pd
from pathlib import Path
DATA = Path(__file__).parent / "data"
rng = np.random.default_rng(42)

GLOBAL = [("w3.org","Standards",1994),("microsoft.com","Technology",1994),("google.com","Search",1998),("yahoo.com","Search/Portal",1994),
("altavista.com","Search",1995),("apple.com","Technology",1996),("mozilla.org","Technology",1998),("bbc.com","News",1997),("cnn.com","News",1995),
("nytimes.com","News",1996),("theguardian.com","News",1999),("reuters.com","News",1997),("geocities.com","Communities",1995),("amazon.com","E-commerce",1995),
("ebay.com","E-commerce",1995),("paypal.com","Fintech",1999),("alibaba.com","E-commerce",1999),("wikipedia.org","Reference",2001),("facebook.com","Social",2004),
("youtube.com","Video",2005),("reddit.com","Communities",2005),("myspace.com","Social",2003),("netscape.com","Technology",1996),("aol.com","Portal/ISP",1996),
("slashdot.org","Communities",1997),("craigslist.org","Classifieds",1997),("mit.edu","Education",1996),("stanford.edu","Education",1996),("nasa.gov","Government",1996),("twitter.com","Social",2006)]
MONGOLIA = [("montsame.mn","News",2001),("gov.mn","Government",2002),("parliament.mn","Government",2005),("mongolbank.mn","Banking",2002),("num.edu.mn","Education",1999),
("must.edu.mn","Education",2000),("magicnet.mn","ISP/IT",1998),("univision.mn","ISP/IT",2000),("mnb.mn","News",2002),("news.mn","News",2006),("olloo.mn","News",2002),
("gogo.mn","News",2009),("ikon.mn","News",2013),("sonin.mn","News",2012),("khanbank.com","Banking",2003),("golomtbank.com","Banking",2000),("xacbank.mn","Banking",2002),
("statebank.mn","Banking",2009),("ebarimt.mn","Fintech",2013),("unegui.mn","Classifieds",2010),("shoppy.mn","E-commerce",2013),("mmarket.mn","E-commerce",2015),("e-mongolia.mn","Government",2020)]

PERIODS = {"G1":(1996,2000),"G2":(2001,2005),"G3":(2006,2010),"G4":(2011,2015),"G5":(2016,2026),
           "M1":(1996,2000),"M2":(2001,2007),"M3":(2008,2013),"M4":(2014,2019),"M5":(2020,2026)}
def period_of(year, ds):
    for k,(a,b) in PERIODS.items():
        if k.startswith(ds[0]) and a <= year <= b: return k

sig = lambda x: 1/(1+np.exp(-x))
# flag -> (curve fn of effective year, mongolia lag in years)
CURVES = {
 "has_viewport_meta": (lambda y: sig((y-2012)/1.3), 4),
 "uses_flexbox":      (lambda y: sig((y-2015)/1.3), 4),
 "uses_grid":         (lambda y: sig((y-2019)/1.2), 3),
 "uses_webfonts":     (lambda y: sig((y-2012)/1.5), 3),
 "has_search":        (lambda y: sig((y-2003)/2.0), 2),
 "has_login":         (lambda y: sig((y-2007)/2.5), 3),
 "uses_jquery":       (lambda y: sig((y-2008)/1.5)*(1-sig((y-2020)/2)), 3),
 "table_layout":      (lambda y: 1-sig((y-2003)/2.0), 3),
 "flash_embed":       (lambda y: sig((y-2001)/1.5)*(1-sig((y-2012)/1.2)), 2),
}
TIER = {"has_viewport_meta":"C","uses_flexbox":"C","uses_grid":"C","uses_webfonts":"C","has_search":"H","has_login":"H","uses_jquery":"H","table_layout":"H","flash_embed":"C"}
LABEL = {"has_viewport_meta":"Responsive viewport meta","uses_flexbox":"CSS flexbox","uses_grid":"CSS grid","uses_webfonts":"Web fonts","has_search":"Search feature",
 "has_login":"Login feature","uses_jquery":"jQuery","table_layout":"Table-based layout","flash_embed":"Flash/embed objects"}

def generate():
    DATA.mkdir(exist_ok=True)
    sites, rows = [], []
    for ds, lst in (("Global",GLOBAL),("Mongolia",MONGOLIA)):
        for dom, cat, launch in lst:
            first_year = max(launch, 1996)
            site_bias = rng.normal(0, 1.0)  # site-level early/late adopter shift (years)
            yrs = []
            for y in range(first_year, 2027):
                keep = (0.97 if ds=="Global" else (0.45 if y<=2007 else 0.88))  # Mongolian early archive sparsity
                if rng.random() > keep: continue
                lag = 0
                row = dict(domain=dom, dataset=ds, category=cat, year=y, period_id=period_of(y, ds))
                for f,(fn,mlag) in CURVES.items():
                    eff = y - (mlag if ds=="Mongolia" else 0) - site_bias
                    row[f] = int(rng.random() < fn(eff))
                m = 0 if ds=="Global" else 4
                g = sig((y-m-2009)/4)
                row["n_scripts"] = int(rng.poisson(0.3 + 22*g)); row["n_images"] = int(rng.poisson(8 + 50*g))
                row["n_links"] = int(rng.poisson(40 + 120*g)); row["n_headings"] = int(rng.poisson(3 + 10*g))
                row["content_length_kb"] = round(float(rng.lognormal(np.log(12 + 180*g), 0.5)),1)
                row["extraction_completeness"] = round(float(np.clip(rng.normal(0.95 - 0.2*g*(y>2010), 0.05), 0.3, 1)),2)
                rows.append(row); yrs.append(y)
            sites.append(dict(domain=dom, website_name=dom.split(".")[0].title(), country="Global" if ds=="Global" else "Mongolia", dataset=ds, category=cat,
                founded_year=launch, first_archived_capture=min(yrs) if yrs else None, latest_archived_capture=max(yrs) if yrs else None,
                verification_status="SIMULATED"))
    pd.DataFrame(sites).to_csv(DATA/"websites.csv", index=False)
    pd.DataFrame(rows).to_csv(DATA/"captures_features.csv", index=False)
    ms = [("Global",1991,"First website goes online","Tim Berners-Lee's CERN site",True),("Global",1994,"W3C founded","Standards body created",True),
     ("Global",1998,"Google launches","Search minimalism era begins",True),("Global",2004,"Facebook launches","Social web paradigm",True),
     ("Global",2007,"iPhone released","Mobile web becomes mainstream",True),("Global",2010,"'Responsive web design' coined","Ethan Marcotte's article",True),
     ("Global",2020,"Flash end-of-life (Dec 2020)","Plugin era closes",True),
     ("Mongolia",1996,"First internet gateway (DataCom)","First ISP in Mongolia",True),("Mongolia",2003,"ICTA established","ICT regulator/agency",True),
     ("Mongolia",2005,"E-Mongolia National Programme","Policy milestone",True),("Mongolia",2012,"ICT Vision 2021","Policy milestone",True),
     ("Mongolia",2016,"4G rollout begins","Mobile-first transition",True),("Mongolia",2020,"E-Mongolia single portal","Digital government",True)]
    pd.DataFrame(ms, columns=["dataset","year","title","description","is_historical_event"]).to_csv(DATA/"milestones.csv", index=False)

if __name__ == "__main__": generate(); print("data generated")
