# Une ligne = une souris. -99 = « non mesuré »
# dans le cahier de labo : manquant dès la lecture
options(width = 50)  # sorties étroites
df <- read.csv("souris.csv",
               na.strings = c("NA", "-99"))
# Type de chaque colonne (num, chr...)
str(df)
# Nombre de manquants par colonne
colSums(is.na(df))
# Groupes équilibrés ? souris par groupe et sexe
table(df$groupe, df$sexe)
# Cages par groupe (unité, § 2) : un couple
# cage-groupe par cage, puis on compte
table(unique(df[, c("cage", "groupe")])$groupe)
# Valeurs plausibles ? min, max, nombre de NA
summary(df$poids_j28)
