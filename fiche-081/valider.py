"""Valide le juge (juge.py) sur les 16 traces notées à la main
(humain.jsonl), critère par critère, comme la fiche 74."""
import pandas as pd
from juge import juger

t = pd.read_json("traces.jsonl", lines=True)
h = pd.read_json("humain.jsonl", lines=True)
v = pd.DataFrame([juger(x) for x in t.loc[h.ligne].itertuples()])
for c in ("repond", "fondee"):
    ok = v[c] == h[c]
    print(f"{c} : accord {ok.sum()}/{len(h)},",
          f"humain non {(~h[c]).sum()},",
          f"écarts {list(h.ligne[~ok])}")  # à relire
