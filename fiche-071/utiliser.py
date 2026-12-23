import textwrap

from index import chercher

# 5. Évaluer la recherche : la bonne source
#    sort-elle en premier ?
TESTS = [
    ("quand traite-t-on la septoriose", "ble.txt"),
    ("que faire contre le mildiou", "vigne.txt"),
    ("que mesure la conductivité", "sol.txt"),
    ("quand semer les céréales", "ble.txt"),
]
for q, attendu in TESTS:
    r = chercher(q, k=1)
    trouve = r[0][1] if r else "aucun"  # source
    ok = "OK  " if trouve == attendu else "RATÉ"
    print(ok, f"{q:32}", trouve)

# 6. Le prompt : consigne + extraits numérotés
def prompt(question):
    lignes = [f"[{n}] ({src}) {texte}"
              for n, (_, src, texte)
              in enumerate(chercher(question), 1)]
    return ("Réponds avec ces extraits seulement"
            " et cite-les [n]. Sinon, dis « je ne"
            " sais pas ».\n" + "\n".join(lignes)
            + f"\nQuestion : {question}")

# Affichage replié à 50 caractères
q = "quand traite-t-on la septoriose"
for ligne in prompt(q).splitlines():
    print(textwrap.fill(ligne, 50,
                        subsequent_indent="    "))
