"""Q4_0 contre Q8_0 : mêmes questions."""
from afficher import afficher  # mise en forme
from demander import demander
from serveur import GGUF, memoire, servir, vitesse

QUESTIONS = [
    "Quelle est la capitale de l'Australie ?",
    "Combien de jours a une année bissextile ?"]
EXTRAIT = ("Extrais en JSON (clés espece, n, date "
           "AAAA-MM-JJ) : « Le 12 mars 2026, 48 "
           "échantillons de Vitis vinifera ont "
           "été séquencés. »")

for quant in ["Q4_0", "Q8_0"]:
    modele = GGUF / f"Qwen3-0.6B-{quant}.gguf"
    with servir(modele) as pid:  # llama-server
        reponses = [demander(q + " Une phrase.")
                    for q in QUESTIONS]
        brut = demander(EXTRAIT)
        en_json = demander(EXTRAIT, contraint=True)
        pic_go = memoire(pid)  # pic de mémoire

    debit = vitesse(modele)  # llama-bench, tokens/s
    afficher(quant, modele, pic_go, debit,
             reponses, brut, en_json)
