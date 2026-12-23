import json
from pathlib import Path
import plotly.io as pio

html = Path("delai.html").read_text("utf-8")
mo = len(html.encode()) / 1e6
print(f"delai.html : {mo:.1f} Mo")
# Plotly.newPlot(id, [traces], {layout}) : JSON
dec = json.JSONDecoder()
i = html.index("[", html.rindex("newPlot("))
traces, j = dec.raw_decode(html, i)  # j : fin
mise_en_page, _ = dec.raw_decode(
    html, html.index("{", j))
print("traces :", [t["name"] for t in traces])
print("titre :", mise_en_page["title"]["text"])
# relire la figure, l'écrire sans plotly.js
fig = pio.from_json(json.dumps(
    {"data": traces, "layout": mise_en_page}))
cdn = fig.to_html(include_plotlyjs="cdn")
ko = len(cdn.encode()) / 1e3
print(f'avec "cdn" : {ko:.0f} ko')
