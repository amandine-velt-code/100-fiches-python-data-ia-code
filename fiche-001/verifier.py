# Le LLM affirme : « Du 3 mars au 17 juin 2027,
# il y a 104 jours. » On recalcule.
from datetime import date  # l'outil des dates

ecart = date(2027, 6, 17) - date(2027, 3, 3)
print(ecart.days)  # 106 : erreur de 2 jours

# Compter les « r » : un travail pour le code
print("fraisier".count("r"))  # 2

# Moyenne = total (sum) / nombre de notes (len)
notes = [12.5, 14, 9.75, 16, 11.25]
print(sum(notes) / len(notes))  # 12.7
