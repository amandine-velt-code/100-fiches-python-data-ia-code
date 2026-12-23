import anthropic
from outils import FONCTIONS, OUTILS

client = anthropic.Anthropic()

# 3. La boucle : le modèle demande, on exécute
question = "p12 dépasse-t-elle la moyenne ?"
messages = [{"role": "user", "content": question}]
for tour in range(5):         # garde-fou : 5 tours
    rep = client.messages.create(
        model="claude-opus-5-6", max_tokens=16000,
        tools=OUTILS, messages=messages)
    if rep.stop_reason != "tool_use":
        break             # fini, ou autre arrêt
    messages.append({"role": "assistant",
                     "content": rep.content})
    resultats = []
    for bloc in rep.content:
        if bloc.type != "tool_use":
            continue
        try:
            r = FONCTIONS[bloc.name](**bloc.input)
            erreur = False
        except Exception as e:  # renvoyée au modèle
            r, erreur = f"erreur : {e!r}", True
        print(f"tour {tour} : {bloc.name}"
              f"({bloc.input})\n  -> {r}")
        resultats.append({
            "type": "tool_result",
            "tool_use_id": bloc.id,  # même id
            "content": str(r), "is_error": erreur})
    messages.append({"role": "user",
                     "content": resultats})
else:
    raise SystemExit("arrêt : trop de tours")

if rep.stop_reason != "end_turn":
    raise SystemExit(f"arrêt : {rep.stop_reason}")
print(rep.content[-1].text)
