import textwrap
import anthropic
from outils_labo import decrire, taux_echec

client = anthropic.Anthropic()  # ANTHROPIC_API_KEY
SYSTEME = """Tu aides un service de séquençage.
Deux phrases au plus. Chaque chiffre vient d'un
outil, sinon dis que tu ne sais pas."""
question = "Plantes a-t-elle trop d'échecs ?"
runner = client.beta.messages.tool_runner(
    model="claude-opus-5-6",
    max_tokens=16000,  # taille max d'une réponse
    system=SYSTEME, tools=[decrire, taux_echec],
    max_iterations=6,       # limite de tours
    messages=[{"role": "user",
               "content": question}])
tokens = 0  # entrée + sortie, hors cache (§ 5)
for tour, rep in enumerate(runner):  # 1 réponse
    tokens += (rep.usage.input_tokens
               + rep.usage.output_tokens)
    if rep.stop_reason != "tool_use":
        break               # réponse finale
    # exécute les outils (une seule fois)
    res = runner.generate_tool_call_response()
    appels = [b for b in rep.content
              if b.type == "tool_use"]
    for b, r in zip(appels, res["content"]):
        print(f"tour {tour} : {b.name}({b.input})")
        print(textwrap.fill(  # coupe à 52 car.
            r["content"], 52,
            initial_indent="   -> ",
            subsequent_indent="      "))
if rep.stop_reason != "end_turn":  # limite, refus
    raise SystemExit(f"arrêt : {rep.stop_reason}")
texte = next(b.text for b in rep.content
             if b.type == "text")
print(textwrap.fill(texte, 52))
print("tokens :", tokens)
