import numpy as np
from scipy import stats
from statsmodels.stats.power import TTestIndPower

# 1. Combien de plantes par groupe ?
# plus petit effet utile : 2 cm ; écart-type : 4 cm
d = 2 / 4                            # d de Cohen
calc = TTestIndPower()
n = calc.solve_power(effect_size=d, alpha=0.05,
                     power=0.80)
print(f"n par groupe : {n:.1f} -> {np.ceil(n):.0f}")
# puissance si on se limite à 12 par groupe
p = calc.power(effect_size=d, nobs1=12, alpha=0.05)
print(f"puissance avec 12 par groupe : {p:.2f}")

# 2. Vérifier par simulation : 2 000 essais fictifs
rng = np.random.default_rng(34)      # graine fixée
ok = 0
for _ in range(2000):
    # moyenne, écart-type, nombre de plantes
    a = rng.normal(20, 4, 64)        # témoins
    b = rng.normal(22, 4, 64)        # + 2 cm
    # True vaut 1 : ok augmente si p < 0,05
    ok += stats.ttest_ind(a, b).pvalue < 0.05
print(f"puissance simulée (64) : {ok / 2000:.2f}")

# 3. Plan en blocs, réduit pour l'affichage :
# 4 tables, 3 témoins et 3 azote tirés au sort
# par table (pour 128 plantes : 16 et 16)
lot = ["temoin"] * 3 + ["azote"] * 3
for t in range(1, 5):
    tirage = rng.permutation(lot)    # nouvel ordre
    print("table", t, " ".join(tirage))
