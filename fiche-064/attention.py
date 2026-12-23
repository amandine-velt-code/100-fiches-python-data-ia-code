import math
import torch
import torch.nn.functional as F

torch.manual_seed(46)            # graine
n, d = 5, 8                      # 5 tokens, d = 8
X = torch.randn(n, d)            # leurs embeddings
# Trois matrices d×d : apprises en réalité, tirées
# ici au hasard (divisées pour rester petites)
Wq, Wk, Wv = (torch.randn(d, d) / math.sqrt(d)
              for _ in range(3))
Q = X @ Wq                       # requêtes
K = X @ Wk                       # clés
V = X @ Wv                       # valeurs
scores = Q @ K.T / math.sqrt(d)  # requête · clé
# Masque causal : un token ne voit pas la suite
# True au-dessus de la diagonale = le futur
futur = torch.ones(n, n, dtype=torch.bool).triu(1)
scores = scores.masked_fill(futur, -math.inf)
# -inf donne un poids 0 après le softmax
poids = scores.softmax(dim=-1)   # par ligne
sortie = poids @ V               # mélange des V
print(poids.round(decimals=2))

# La même chose en une ligne (et plus rapide)
ref = F.scaled_dot_product_attention(
    Q, K, V, is_causal=True)
print(torch.allclose(sortie, ref, atol=1e-6))
