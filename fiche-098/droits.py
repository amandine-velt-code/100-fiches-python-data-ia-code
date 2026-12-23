from index import DROITS, Q, chercher, df

GROUPES = ["tous", "rh", "direction"]  # tous
g = dict(zip(df.id, df.groupe))  # id -> groupe
for nom in ("masqué", "après", "avant"):
    lus, rap = 0, []
    for q in Q.itertuples():
        ok = DROITS[q.qui]  # groupes du lecteur
        cible = ok if nom == "avant" else GROUPES
        r = chercher(q.question, cible)
        if nom == "après":  # classer, puis filtrer
            r = r[r.groupe.isin(ok)]
        lus += (~r.groupe.isin(ok)).sum()
        att = [a for a in q.attendus if g[a] in ok]
        rap += [a in {*r.id} for a in att]
    r3 = sum(rap) / len(rap)  # rappel@3
    print(f"{nom:7} rappel@3 {r3:.2f}  interdits"
          f" lus : {lus}")
