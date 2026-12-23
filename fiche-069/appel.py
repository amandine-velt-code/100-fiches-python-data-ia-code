from pathlib import Path

import anthropic

# 1. Clé lue dans ANTHROPIC_API_KEY, pas écrite
client = anthropic.Anthropic(
    timeout=60,      # secondes par tentative
    max_retries=3)   # nouvelles tentatives

# 2. Contexte stable en premier, mis en cache
guide = Path("guide.txt").read_text("utf-8")
bloc = {"type": "text", "text": guide,
        "cache_control": {"type": "ephemeral"}}
question = "Qui cause le mildiou de la vigne ?"
try:
    rep = client.messages.create(
        model="claude-opus-5-6",  # ID exact
        max_tokens=1000,          # plafond sortie
        system=[bloc],
        messages=[{"role": "user",
                   "content": question}])
except anthropic.RateLimitError:
    raise SystemExit("quota : 3 reprises en vain")
except anthropic.APIStatusError as e:
    raise SystemExit(f"erreur HTTP {e.status_code}")
except anthropic.APIError as e:  # délai, réseau
    raise SystemExit(f"échec : {e}")

# 3. Vérifier pourquoi la réponse s'arrête
if rep.stop_reason != "end_turn":
    raise SystemExit(f"arrêt : {rep.stop_reason}")
for bloc in rep.content:  # réflexion, puis texte
    if bloc.type == "text":
        print(bloc.text)

# 4. Journaliser les tokens et estimer le coût
u = rep.usage
# $ par million de tokens, Opus 5.6, au 22/12/2026
prix = {"entrée": 4, "mise en cache": 5,
        "relue en cache": 0.20, "sortie": 20}
n = {"entrée": u.input_tokens,
     "mise en cache": u.cache_creation_input_tokens,
     "relue en cache": u.cache_read_input_tokens,
     "sortie": u.output_tokens}
cout = sum(n[k] * prix[k] for k in n) / 1e6
for k in n:
    print(f"{k:>14} : {n[k]:5} tokens")
print(f"coût estimé : {cout:.5f} $")
print("identifiant :", rep._request_id)
