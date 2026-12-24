import pandas as pd
import plotly.express as px

d = pd.read_csv("echantillons.csv",
                parse_dates=["recu", "rendu"])
d = d.dropna(subset=["rendu"])  # rendus seuls
d["delai"] = (d["rendu"] - d["recu"]).dt.days
d["mois"] = d["rendu"].dt.strftime("%Y-%m")

# format long : une ligne par mois et équipe
m = (d.groupby(["mois", "equipe"],
               as_index=False)
      .agg(delai=("delai", "median"),
           n=("delai", "size")))
# Okabe-Ito : distinctes pour les daltoniens
okabe = ["#0072B2", "#E69F00",
         "#009E73", "#CC79A7"]

fig = px.line(
    m, x="mois", y="delai", color="equipe",
    symbol="equipe", custom_data=["n"],  # formes
    labels={"mois": "Mois de rendu",
            "delai": "Délai médian (j)",
            "equipe": "Équipe"},
    color_discrete_sequence=okabe,
    template="simple_white",
    title="Délai médian de rendu par équipe")
fig.update_traces(hovertemplate=(  # infobulle
    "%{y} j (%{customdata[0]} rendus)"))
# une infobulle pour les 4 équipes, virgule
fig.update_layout(hovermode="x unified",
                  separators=", ")
fig.update_xaxes(type="category",  # pas date
                 categoryorder="category ascending")
fig.add_hline(y=10, line_width=1.5,  # pièges
              line_dash="dot", opacity=1,
              annotation_text="objectif 10 j")
fig.write_html("delai.html",
               include_plotlyjs=True,  # hors ligne
               config={"displaylogo": False,
                       "showSendToCloud": False})
