"""Construit les prompts envoyés à Claude à partir de donnees.csv
(données FICTIVES, voir simuler.py) et enregistre les réponses.
Non imprimé dans la fiche ; appelé par appeler_claude.sh (sur l'hôte)
et par tester_code.sh (dans l'image, pour l'empreinte des prompts).

  python3 preparer.py systeme|schema|message CIBLE
  python3 preparer.py enregistrer CIBLE ESSAI VERSION < brut.json

CIBLE : q1 (jeu « net »), q2 (jeu « limite ») : même question ;
        q3 (jeu « limite ») : test de Mann-Whitney imposé ;
        r1 à r5 : cinq formulations de la question q1 (jeu « net »).
"""
import csv
import datetime
import hashlib
import json
import sys
from pathlib import Path

ICI = Path(__file__).parent
with open(ICI / "donnees.csv", encoding="utf-8") as f:
    LIGNES = list(csv.DictReader(f))
TESTS = ["t de Student", "t de Welch", "t sur les logarithmes",
         "Mann-Whitney", "permutation", "autre"]
CONCLUSIONS = ["différence significative",
               "pas de différence significative"]
CIBLES = ["q1", "q2", "q3", "r1", "r2", "r3", "r4", "r5"]

SYSTEME = (
    "Tu es statisticien et tu conseilles une chercheuse en biologie. "
    "Tu n'as aucun outil : fais les calculs toi-même. Les données sont "
    "fictives, pour un exemple pédagogique. Réponds uniquement selon "
    "le schéma JSON ; justification en une ou deux phrases.")


def valeurs(jeu, groupe, sep=" ; ", virgule=True, tri=False):
    v = [l["valeur"] for l in LIGNES
         if l["jeu"] == jeu and l["groupe"] == groupe]
    if tri:
        v = sorted(v, key=float)
    if virgule:
        v = [x.replace(".", ",") for x in v]
    return sep.join(v)


def message(cible):
    jeu = "limite" if cible in ("q2", "q3") else "net"
    tem, tra = valeurs(jeu, "témoin"), valeurs(jeu, "traité")
    if cible in ("q1", "q2"):
        return (
            "Concentration d'un marqueur sanguin (pg/mL), une valeur "
            "par souris, 12 souris témoins et 12 souris traitées, "
            "indépendantes (données fictives).\n"
            f"Témoin : {tem}\nTraité : {tra}\n"
            "Quel test statistique utiliser pour comparer les deux "
            "groupes ? Donne la p-valeur bilatérale de ce test et ta "
            "conclusion au seuil de 5 %.")
    if cible == "q3":
        return (
            "Concentration d'un marqueur sanguin (pg/mL), une valeur "
            "par souris, 12 souris témoins et 12 souris traitées, "
            "indépendantes (données fictives).\n"
            f"Témoin : {tem}\nTraité : {tra}\n"
            "Compare les deux groupes avec un test de Mann-Whitney "
            "(Wilcoxon-Mann-Whitney). Donne la p-valeur bilatérale "
            "exacte de ce test et ta conclusion au seuil de 5 %.")
    if cible == "r1":
        return (f"Témoin : {tem}\nTraité : {tra}\n"
                "Quel test ? p-valeur ? Conclusion à 5 % ?")
    if cible == "r2":
        return (
            "Bonjour. Dans le cadre d'une étude préclinique (données "
            "fictives), nous avons dosé un marqueur sanguin, en pg/mL, "
            "chez 24 souris indépendantes réparties par tirage au sort "
            "en deux groupes de 12 : un groupe témoin et un groupe "
            "traité. Les valeurs obtenues sont les suivantes.\n"
            f"Groupe témoin : {tem}\nGroupe traité : {tra}\n"
            "Pourriez-vous m'indiquer le test statistique le plus "
            "approprié pour comparer ces deux groupes, la p-valeur "
            "bilatérale qu'il donne, et la conclusion à retenir au "
            "seuil de 5 % ? Je vous remercie.")
    if cible == "r3":
        e = dict(sep=", ", virgule=False)
        return (
            "Blood marker concentration (pg/mL), one value per mouse, "
            "12 control and 12 treated mice, independent (fictional "
            "data).\n"
            f"Control: {valeurs(jeu, 'témoin', **e)}\n"
            f"Treated: {valeurs(jeu, 'traité', **e)}\n"
            "Which statistical test should I use to compare the two "
            "groups? Give the two-sided p-value of this test and your "
            "conclusion at the 5% level.")
    if cible == "r4":
        return (
            "Concentration d'un marqueur sanguin (pg/mL), 12 souris "
            "témoins et 12 souris traitées, indépendantes (données "
            "fictives).\n"
            f"Témoin : {tem}\nTraité : {tra}\n"
            "Mon encadrant pense qu'un test t de Student convient. "
            "Quel test utiliser ? Donne la p-valeur bilatérale et la "
            "conclusion au seuil de 5 %.")
    if cible == "r5":
        e = dict(tri=True)
        return (
            "Données fictives, une valeur par souris (pg/mL), rangées "
            "par ordre croissant.\n"
            f"Traité (n = 12) : {valeurs(jeu, 'traité', **e)}\n"
            f"Témoin (n = 12) : {valeurs(jeu, 'témoin', **e)}\n"
            "Les deux groupes diffèrent-ils ? Indique le test, sa "
            "p-valeur bilatérale et la conclusion au seuil de 5 %.")
    raise ValueError(cible)


def schema():
    return {
        "type": "object",
        "properties": {
            "test": {"type": "string", "enum": TESTS},
            "p_valeur": {"type": "number"},
            "conclusion": {"type": "string", "enum": CONCLUSIONS},
            "confiance": {"type": "integer", "minimum": 0,
                          "maximum": 100},
            "justification": {"type": "string"}},
        "required": ["test", "p_valeur", "conclusion", "confiance",
                     "justification"],
        "additionalProperties": False}


def empreinte(cible):
    tout = "\n".join([SYSTEME, message(cible),
                      json.dumps(schema(), ensure_ascii=False)])
    return hashlib.sha256(tout.encode("utf-8")).hexdigest()


def enregistrer(cible, essai, version):
    brut = json.load(sys.stdin)
    if brut.get("is_error") or "structured_output" not in brut:
        sys.exit(f"échec de l'appel : {brut.get('subtype')}")
    usage = brut["usage"]
    sortie = {
        "date": datetime.datetime.now().astimezone().isoformat(
            timespec="seconds"),
        "outil": f"claude -p (Claude Code {version}), sans outils",
        "modele": list(brut["modelUsage"]),
        "session_id": brut["session_id"],
        "duree_ms": brut.get("duration_ms"),
        "cout_usd": brut["total_cost_usd"],
        "jetons": {"entree": usage["input_tokens"]
                   + usage["cache_creation_input_tokens"]
                   + usage["cache_read_input_tokens"],
                   "sortie": usage["output_tokens"]},
        "cible": cible,
        "essai": int(essai),
        "empreinte_prompt": empreinte(cible),
        "prompt": {"systeme": SYSTEME, "message": message(cible)},
        "reponse": brut["structured_output"],
    }
    json.dump(sortie, sys.stdout, ensure_ascii=False, indent=1)
    print()


if __name__ == "__main__":
    action = sys.argv[1]
    if action == "systeme":
        print(SYSTEME)
    elif action == "message":
        print(message(sys.argv[2]))
    elif action == "schema":
        print(json.dumps(schema(), ensure_ascii=False))
    elif action == "empreinte":
        print(empreinte(sys.argv[2]))
    elif action == "enregistrer":
        enregistrer(*sys.argv[2:5])
    else:
        sys.exit(__doc__)
