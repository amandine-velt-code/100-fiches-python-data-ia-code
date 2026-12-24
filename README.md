# 100 fiches pour maîtriser Python, la data et l'IA · code et données

Ce dépôt accompagne le livre **100 fiches pour maîtriser Python, la data et l'IA** d'Amandine Velt (2026), disponible sur Amazon (lien ajouté ici dès la parution).
Site de l'autrice, mises à jour et corrections : [amandinevelt.fr](https://amandinevelt.fr).

Chaque fiche du livre est une double page : la théorie à gauche, un exemple à droite. Ce dépôt contient le **code et les
données de ces exemples**, pour les refaire tourner, les modifier et les appliquer à vos propres données. Les
explications, les schémas, les pièges à éviter et les sources sont dans le livre : le code seul ne les remplace pas.

## Organisation

- Un dossier par fiche, au numéro du livre : `fiche-025/` contient l'exemple de la fiche 25.
- Dans chaque dossier : les scripts (`.py`, `.R`, `.sh`, `.qmd`), les données simulées (`.csv`, `.json`, `.jsonl`)
  et les **sorties attendues** (`sortie_*.txt`), c'est-à-dire exactement ce que le livre imprime sous le code.
- Les données sont **simulées** avec une graine fixe (souvent par un script `simuler.py`) : aucune donnée réelle de
  patient, d'entreprise ou de laboratoire. Relancer la simulation redonne les mêmes fichiers.
- Quelques fiches n'ont pas de code (la fiche 2, par exemple) : elles n'ont pas de dossier ici.

## Installer

Le livre a été vérifié en décembre 2026 avec **Python 3.15** et **R 4.6**. Chaque fiche indique, en tête, les
versions des bibliothèques utilisées : en cas de doute, installez celles-là.

Python, avec [uv](https://docs.astral.sh/uv/) (recommandé) ou `venv` :

```bash
git clone https://github.com/amandine-velt-code/100-fiches-python-data-ia-code.git
cd 100-fiches-python-data-ia-code
uv venv --python 3.15 && source .venv/bin/activate      # Windows : .venv\Scripts\activate
uv pip install -r requirements.txt                        # ou : python -m pip install -r requirements.txt
```

`requirements.txt` donne les versions exactes utilisées pour le livre. Inutile de tout installer pour une seule fiche :
les `import` en tête de chaque script disent ce qu'il faut.

R (fiches de statistiques, de tableaux de bord et d'études de cas), depuis R 4.6 :

```r
install.packages(c("MASS", "boot", "bslib", "emmeans", "jsonlite", "lmerTest", "mice", "renv", "shiny", "survival"))
# fiche 93 (RNA-seq) : paquets Bioconductor
install.packages("BiocManager"); BiocManager::install(c("DESeq2", "edgeR"))
```

## Lancer un exemple

Placez-vous dans le dossier de la fiche, lancez le script, puis comparez à la sortie attendue :

```bash
cd fiche-025
python grouper.py                # Python
Rscript analyse.R                # R : le nom du script est donné dans la fiche
diff <(python grouper.py) sortie_grouper.txt && echo "identique au livre"
```

- Les scripts lisent leurs fichiers par un chemin relatif : lancez-les **depuis leur dossier**.
- De petites différences de dernière décimale peuvent venir d'une autre version de bibliothèque ou d'un autre
  processeur ; une différence nette signale une version différente : comparez à l'en-tête de la fiche.
- Les fichiers `tout_relancer.sh` ou `lancer.sh`, quand ils existent, enchaînent les étapes d'une fiche.

## Exemples qui appellent un LLM (parties 9 et 10, fiches 86, 98, 99)

- **Sans clé ni frais** : ces exemples tournent contre un **faux serveur** local (`faux_serveur.py`, `faux_modele.py`,
  `serveur.py`…), un petit programme qui imite les réponses de l'API. C'est ce que montre la sortie étiquetée
  « Sortie avec un faux serveur » dans le livre. Le script de lancement de la fiche démarre ce serveur.
- **Réponses réelles enregistrées** : quand le livre montre une « Sortie réelle, Claude Opus 5.6 », les réponses du
  vrai modèle sont enregistrées dans un dossier `reponses/` (avec date, modèle et coût) et peuvent être rejouées sans
  rappeler le modèle (variable `REJOUER=reponses` dans les fiches qui le proposent). Elles ont été obtenues le
  23/12/2026 avec Claude Code (`claude -p`), une consigne de neutralité ajoutée au prompt système (« n'utilise aucune
  information sur l'utilisateur ou sur son compte ») : le code des fiches ne la contient pas ; elle est ajoutée
  par l'intermédiaire `outils/neutre/claude`, à placer en tête du PATH (`PATH="$PWD/outils/neutre:$PATH"`).
- **Avec la vraie API** : définissez la clé dans une variable d'environnement (`ANTHROPIC_API_KEY`, jamais dans un
  fichier versionné, voir la fiche 16), puis lancez le script sans le faux serveur. Les appels sont alors facturés,
  et les réponses varient d'un appel à l'autre : c'est normal (fiche 86).

## Remarques

- **Windows** : les scripts `.sh` demandent un terminal bash (Git Bash ou WSL) ; le fichier `.gitattributes` garde
  leurs fins de ligne au format Unix. Les commandes propres à Windows indiquées dans le livre n'y ont pas été exécutées.
- **Conteneurs** (fiche 91) : le `Dockerfile` et les commandes demandent Docker ou Apptainer installés.
- **Modèles locaux** (fiche 68) : Ollama et les poids des modèles ne sont pas inclus (plusieurs gigaoctets).

## Licences

- Code : licence MIT (fichier `LICENSE`).
- Données des dossiers (`.csv`, `.json`, `.jsonl`, `.txt`) : licence Creative Commons Attribution 4.0 (CC BY 4.0).
- Le texte et les schémas du livre ne font pas partie de ce dépôt : © Amandine Velt, tous droits réservés.

## Erreurs, questions

Une erreur, un exemple qui ne tourne plus avec une nouvelle version : ouvrez une demande (« issue ») sur ce dépôt,
ou écrivez via [amandinevelt.fr](https://amandinevelt.fr). Les corrections sont signalées sur le site.

## Les fiches

**Partie 1 · Travailler avec une IA (Claude, ChatGPT…)**

- [`fiche-001/`](fiche-001/) · Ce que les LLM font bien, ce qu'ils font mal
- 002 · Écrire un bon prompt : la méthode (pas de code)
- [`fiche-003/`](fiche-003/) · Donner du contexte : rôle, exemples, fichiers, format de sortie
- [`fiche-004/`](fiche-004/) · Vérifier une réponse d'IA : hallucinations, sources, contre-tests
- [`fiche-005/`](fiche-005/) · Tokens, fenêtre de contexte, température : les notions à connaître
- [`fiche-006/`](fiche-006/) · Données sensibles : ce qu'on peut envoyer, ou pas

**Partie 2 · Python, les fondations**

- [`fiche-007/`](fiche-007/) · Syntaxe essentielle : types, conditions, boucles
- [`fiche-008/`](fiche-008/) · Listes, dictionnaires, ensembles, compréhensions
- [`fiche-009/`](fiche-009/) · Fonctions : arguments, valeurs de retour, portée
- [`fiche-010/`](fiche-010/) · Texte : chaînes, f-strings, expressions régulières de base
- [`fiche-011/`](fiche-011/) · Fichiers et chemins : pathlib, CSV, JSON
- [`fiche-012/`](fiche-012/) · Erreurs et exceptions : lire un traceback
- [`fiche-013/`](fiche-013/) · Classes et dataclasses
- [`fiche-014/`](fiche-014/) · Environnements et paquets : venv, pip, uv
- [`fiche-015/`](fiche-015/) · Dates et heures : datetime, fuseaux horaires, durées
- [`fiche-016/`](fiche-016/) · Secrets et configuration : variables d'environnement, fichier .env
- [`fiche-017/`](fiche-017/) · Appels web et asynchrone : httpx, asyncio

**Partie 3 · Python, les bonnes pratiques**

- [`fiche-018/`](fiche-018/) · Organiser un projet : modules, dossiers, README
- [`fiche-019/`](fiche-019/) · Tester son code avec pytest
- [`fiche-020/`](fiche-020/) · Git essentiel
- [`fiche-021/`](fiche-021/) · Code lisible : annotations de type, formatage, linter
- [`fiche-022/`](fiche-022/) · Déboguer et journaliser (pdb, logging)

**Partie 4 · Manipuler et visualiser les données**

- [`fiche-023/`](fiche-023/) · NumPy essentiel
- [`fiche-024/`](fiche-024/) · pandas (1) : lire, sélectionner, filtrer
- [`fiche-025/`](fiche-025/) · pandas (2) : grouper, joindre, remodeler
- [`fiche-026/`](fiche-026/) · Nettoyer ses données : manquants, doublons, types, dates
- [`fiche-027/`](fiche-027/) · Valeurs manquantes : comprendre et remplacer
- [`fiche-028/`](fiche-028/) · Valeurs aberrantes : détecter, décider, documenter
- [`fiche-029/`](fiche-029/) · Dates avec pandas : index temporel, rééchantillonnage, fenêtres glissantes
- [`fiche-030/`](fiche-030/) · Données « tidy » : format long et format large
- [`fiche-031/`](fiche-031/) · SQL essentiel pour l'analyse
- [`fiche-032/`](fiche-032/) · Gros fichiers : Parquet, DuckDB, Polars
- [`fiche-033/`](fiche-033/) · Matplotlib : l'anatomie d'une figure
- [`fiche-034/`](fiche-034/) · seaborn : les graphiques statistiques
- [`fiche-035/`](fiche-035/) · Choisir le bon graphique

**Partie 5 · Restituer : graphiques interactifs, tableaux de bord, rapports**

- [`fiche-036/`](fiche-036/) · Concevoir un tableau de bord : indicateurs, filtres, choix de l'outil
- [`fiche-037/`](fiche-037/) · Graphiques interactifs avec Plotly
- [`fiche-038/`](fiche-038/) · Un tableau de bord avec Streamlit
- [`fiche-039/`](fiche-039/) · Un tableau de bord avec Shiny, en R et en Python
- [`fiche-040/`](fiche-040/) · Rapports et tableaux de bord reproductibles avec Quarto

**Partie 6 · Statistiques**

- [`fiche-041/`](fiche-041/) · Statistiques descriptives et distributions
- [`fiche-042/`](fiche-042/) · Choisir son test statistique (arbre de décision)
- [`fiche-043/`](fiche-043/) · p-valeur, intervalle de confiance, taille d'effet
- [`fiche-044/`](fiche-044/) · Bootstrap et tests de permutation
- [`fiche-045/`](fiche-045/) · Corrélation et régression linéaire
- [`fiche-046/`](fiche-046/) · Modèles linéaires généralisés : logistique et Poisson
- [`fiche-047/`](fiche-047/) · Modèles mixtes : effets aléatoires et mesures répétées
- [`fiche-048/`](fiche-048/) · Séries temporelles : décomposer et prévoir
- [`fiche-049/`](fiche-049/) · Tests multiples et corrections
- [`fiche-050/`](fiche-050/) · Plan d'expérience et puissance statistique
- [`fiche-051/`](fiche-051/) · Les pièges : Simpson, causalité, p-hacking

**Partie 7 · Machine learning**

- [`fiche-052/`](fiche-052/) · Le workflow du machine learning de A à Z
- [`fiche-053/`](fiche-053/) · scikit-learn : fit, predict, pipelines
- [`fiche-054/`](fiche-054/) · Préparer les variables : encodage, mise à l'échelle, fuite de données
- [`fiche-055/`](fiche-055/) · Validation croisée et réglage des hyperparamètres
- [`fiche-056/`](fiche-056/) · Métriques de classification : matrice de confusion, ROC, précision-rappel
- [`fiche-057/`](fiche-057/) · Métriques de régression, sur- et sous-apprentissage
- [`fiche-058/`](fiche-058/) · Les algorithmes classiques en une double page
- [`fiche-059/`](fiche-059/) · Non supervisé : clustering et réduction de dimension
- [`fiche-060/`](fiche-060/) · Expliquer un modèle : permutation, dépendance partielle, SHAP
- [`fiche-061/`](fiche-061/) · Après l'entraînement : sauvegarder, servir, surveiller la dérive

**Partie 8 · Deep learning et LLM : les concepts**

- [`fiche-062/`](fiche-062/) · Le réseau de neurones : les concepts
- [`fiche-063/`](fiche-063/) · PyTorch essentiel
- [`fiche-064/`](fiche-064/) · Transformers et attention
- [`fiche-065/`](fiche-065/) · Embeddings et similarité
- [`fiche-066/`](fiche-066/) · Prompt, RAG ou fine-tuning : l'arbre de décision
- [`fiche-067/`](fiche-067/) · Évaluer un modèle génératif
- [`fiche-068/`](fiche-068/) · Modèles ouverts en local : Ollama, quantification, choisir un modèle

**Partie 9 · Construire avec les LLM**

- [`fiche-069/`](fiche-069/) · Appeler un LLM par API : les principes communs
- [`fiche-070/`](fiche-070/) · Sorties structurées : JSON et schémas
- [`fiche-071/`](fiche-071/) · Le RAG en une double page
- [`fiche-072/`](fiche-072/) · Découper ses documents et choisir une base vectorielle
- [`fiche-073/`](fiche-073/) · Recherche hybride et reclassement (re-ranking)
- [`fiche-074/`](fiche-074/) · Évaluer un RAG

**Partie 10 · Construire un agent**

- [`fiche-075/`](fiche-075/) · Agents et outils : la boucle d'un agent
- [`fiche-076/`](fiche-076/) · Créer son agent en Python, pas à pas
- [`fiche-077/`](fiche-077/) · Le harnais d'un agent : contexte, mémoire, garde-fous, budget, traces
- [`fiche-078/`](fiche-078/) · MCP : brancher des outils, écrire un serveur avec FastMCP
- [`fiche-079/`](fiche-079/) · Patrons d'agents : chaîne, routage, orchestrateur, relecteur
- [`fiche-080/`](fiche-080/) · Frameworks d'agents comparés, et quand s'en passer
- [`fiche-081/`](fiche-081/) · Tester et évaluer un agent : traces, jeux de cas, LLM juge
- [`fiche-082/`](fiche-082/) · Sécuriser une application LLM

**Partie 11 · Analyser ses données avec l'IA, de façon rigoureuse**

- [`fiche-083/`](fiche-083/) · Les 10 règles d'or pour analyser ses données avec un assistant IA
- [`fiche-084/`](fiche-084/) · Avant l'analyse : décrire ses données et fixer son plan
- [`fiche-085/`](fiche-085/) · Vérifier une analyse statistique faite par l'IA
- [`fiche-086/`](fiche-086/) · Tester la stabilité des réponses d'une IA
- [`fiche-087/`](fiche-087/) · Coder avec un assistant : méthode et garde-fous
- [`fiche-088/`](fiche-088/) · Du chat au projet reproductible
- [`fiche-089/`](fiche-089/) · Le journal d'analyse IA (modèle à remplir)
- [`fiche-090/`](fiche-090/) · Déclarer l'usage de l'IA dans sa publication

**Partie 12 · Partager et passer à l'échelle**

- [`fiche-091/`](fiche-091/) · Conteneurs : Docker et Apptainer, du portable au cluster
- [`fiche-092/`](fiche-092/) · Stocker et partager ses données : fichiers, bases, cloud, data lake

**Partie 13 · Études de cas : huit métiers, de la question au résultat**

- [`fiche-093/`](fiche-093/) · Biologiste : expression de gènes (RNA-seq)
- [`fiche-094/`](fiche-094/) · Épidémiologiste ou clinicien : cohorte et survie
- [`fiche-095/`](fiche-095/) · Agronome : essais au champ
- [`fiche-096/`](fiche-096/) · Analyste en entreprise : tableau de bord et test A/B
- [`fiche-097/`](fiche-097/) · Data scientist dans l'industrie : maintenance prédictive
- [`fiche-098/`](fiche-098/) · Développeur d'applications IA : RAG sur des documents internes
- [`fiche-099/`](fiche-099/) · Chercheur en sciences humaines : analyser des entretiens avec un LLM
- [`fiche-100/`](fiche-100/) · Doctorant : une thèse reproductible de bout en bout
