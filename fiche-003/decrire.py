# Décrire un fichier sans envoyer ses données
import pandas as pd

# Votre fichier, dans le même dossier que ce script
# sep : séparateur des colonnes (";" ou ",")
df = pd.read_csv("releves.csv", sep=";")

print(df.shape)  # (lignes, colonnes)
# Par colonne : son type et ses valeurs manquantes
print(pd.DataFrame({"type": df.dtypes,
                    "manquantes": df.isna().sum()}))
# Deux lignes réelles : à retirer si confidentiel
print(df.head(2).to_string())
