# Compter les tokens d'un texte
import tiktoken

# Le découpeur de GPT-4o et GPT-5
decoupeur = tiktoken.get_encoding("o200k_base")

for texte in ["Hello, how are you?",
              "Bonjour, comment allez-vous ?",
              "anticonstitutionnellement"]:
    # Le texte devient une liste de numéros
    ids = decoupeur.encode(texte)
    morceaux = [decoupeur.decode([i]) for i in ids]
    print(len(ids), morceaux)
