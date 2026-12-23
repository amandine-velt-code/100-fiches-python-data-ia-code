import anthropic

from valider import Releve, ValidationError

client = anthropic.Anthropic()
note = ("Parcelle P12, blé, récolté le 8 juillet"
        " 2026 : 7,4 t/ha, un peu de septoriose.")
try:
    rep = client.messages.parse(
        model="claude-opus-5-6",
        max_tokens=16000,
        messages=[{"role": "user", "content":
                   "Extrais le relevé : " + note}],
        output_format=Releve)   # schéma imposé
except ValidationError as e:    # invalide, coupée
    raise SystemExit(f"refus : {e.error_count()}")
if rep.stop_reason != "end_turn":
    raise SystemExit(f"arrêt : {rep.stop_reason}")
releve = rep.parsed_output  # objet Releve validé
print(releve.culture, releve.jour, releve.maladies)
