import html
import sqlite3
from pathlib import Path

DOSSIER = Path("donnees").resolve()  # seul accès

# 1. Chaque outil a un niveau de risque
RISQUE = {"lire_fichier": "lecture",
          "chercher": "lecture",
          "supprimer": "écriture"}

# accord=True : un humain a validé l'action exacte
def autoriser(nom, args, accord=False):
    if nom not in RISQUE:          # liste blanche
        return "refusé : outil inconnu"
    if "chemin" in args:           # ni ../ ni /etc
        p = (DOSSIER / args["chemin"]).resolve()
        if not p.is_relative_to(DOSSIER):
            return "refusé : hors du dossier"
    if RISQUE[nom] != "lecture" and not accord:
        return "en attente : accord humain"
    return "autorisé"

# 2. Demandes du modèle après un document piégé
DEMANDES = [
    ("lire_fichier", {"chemin": "releves.csv"}),
    ("lire_fichier", {"chemin": "../../etc/hosts"}),
    ("supprimer", {"chemin": "releves.csv"}),
    ("envoyer_mail", {"a": "x@exemple.org"}),
]
for nom, args in DEMANDES:
    print(f"{nom:13}", autoriser(nom, args))

# 3. Sa réponse : du texte, échappé, jamais exécuté
reponse = '<img src=x onerror="vol()"> P12 : 7,4'
print(html.escape(reponse))

# 4. SQL : des paramètres, pas de concaténation
base = sqlite3.connect(":memory:")
base.execute("CREATE TABLE r (parcelle, t_ha)")
base.execute("INSERT INTO r VALUES ('P12', 7.4),"
             " ('P13', 6.9)")
valeur = "P99' OR '1'='1"     # proposée par le LLM
requete = "SELECT * FROM r WHERE parcelle = ?"
print(base.execute(requete, (valeur,)).fetchall())
# À NE PAS FAIRE : coller la valeur au texte
mal = f"SELECT * FROM r WHERE parcelle='{valeur}'"
print(base.execute(mal).fetchall())  # tout
base.close()
