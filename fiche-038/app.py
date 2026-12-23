import streamlit as st
from calculs import (attentes, charger,
                     indicateurs, precedent)

@st.cache_data      # lu une seule fois,
def donnees():      # pas à chaque clic
    return charger("echantillons.csv")

d = donnees()

# Filtres, dans la barre latérale
liste = sorted(d["mois_rendu"].dropna().unique(),
               reverse=True)
mois = st.sidebar.selectbox("Mois", liste)
equipes = st.sidebar.multiselect(
    "Équipes", sorted(d["equipe"].unique()),
    placeholder="Toutes")
a = attentes(d, len(d))   # avant le filtre
if equipes:                     # vide = toutes
    d = d[d["equipe"].isin(equipes)]
    a = a[a["equipe"].isin(equipes)]

st.title("Échantillons rendus à temps ?")
st.caption(f"Mois : {mois} · équipes : "
           f"{', '.join(equipes) or 'toutes'}")

# Indicateurs, comparés au mois précédent
i = indicateurs(d, mois)
p = indicateurs(d, precedent(mois))
# couleur de l'écart : "off" = ni bien ni mal,
# "inverse" = une baisse est une bonne nouvelle
sens = {"reçus": "off", "délai médian (j)":
        "inverse", "échecs (%)": "inverse"}
for col, k in zip(st.columns(3), sens):
    # pas d'écart si le mois précédent est vide
    e = round(i[k] - p[k], 1) if p["n"] else None
    col.metric(k.capitalize(), i[k], e,
               border=True, delta_color=sens[k])
st.caption(f"Délai et échecs : {i['n']} "
           "échantillons rendus dans le mois.")

g, h = st.columns(2)
g.subheader("Délai médian par mois de rendu")
g.line_chart(d.groupby("mois_rendu")["delai"]
             .median(), y_label="jours")
h.subheader("Les plus longues attentes")
h.dataframe(a.head(10), hide_index=True)
