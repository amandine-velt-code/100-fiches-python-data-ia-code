import time, anthropic

MODELE = "claude-opus-5-6"
client = anthropic.Anthropic()  # ANTHROPIC_API_KEY
N = {"appels": 0, "tokens": 0, "t0": time.time()}

def noter(rep):  # compte l'appel et ses tokens
    if rep.stop_reason != "end_turn":  # coupé…
        raise RuntimeError(rep.stop_reason)
    N["appels"] += 1
    N["tokens"] += (rep.usage.input_tokens
                    + rep.usage.output_tokens)
    return next(b.text for b in rep.content
                if b.type == "text")

def llm(systeme, texte, schema=None):  # un appel
    fmt = {}  # sortie JSON imposée par un schéma
    if schema:
        fmt = {"output_config": {"format": {
            "type": "json_schema",
            "schema": schema}}}
    return noter(client.messages.create(
        model=MODELE, max_tokens=16000,
        system=systeme, messages=[
            {"role": "user", "content": texte}],
        **fmt))

def objet(**champs):  # schéma JSON d'un objet
    return {"type": "object", "properties": champs,
            "required": list(champs),
            "additionalProperties": False}

TEXTE = {"type": "string"}
FAITS = objet(run=TEXTE, cause=TEXTE,
              echantillons={"type": "integer"})
PLAN = objet(taches={"type": "array",
                     "items": TEXTE})
AVIS = objet(ok={"type": "boolean"}, remarque=TEXTE)

def bilan(nom):
    s = time.time() - N["t0"]
    print(f"{nom} : {N['appels']} appels, "
          f"{N['tokens']} tokens, {s:.0f} s")
