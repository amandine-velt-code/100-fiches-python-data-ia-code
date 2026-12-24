# suite de figure.py : m et fig existent
import plotly.graph_objects as go
from plotly.subplots import make_subplots

n = m.groupby("mois")["n"].sum()  # rendus
g = make_subplots(rows=2, cols=1,
                  shared_xaxes=True,
                  subplot_titles=["Rendus",
                      "Délai médian (j)"])

g.add_trace(go.Bar(x=n.index, y=n.values,
                   name="Rendus"), row=1, col=1)
for t in fig.data:  # les 4 traces de px
    g.add_trace(t, row=2, col=1)

g.update_xaxes(type="category")
g.update_layout(hovermode="x unified")
g.write_html("panneaux.html",
             include_plotlyjs="cdn")

print([t.type for t in g.data],
      g.layout.xaxis.matches)
