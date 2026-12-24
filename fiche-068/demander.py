"""Question au serveur local (API OpenAI)."""
import httpx

URL = "http://127.0.0.1:8868/v1/chat/completions"

def demander(question, contraint=False):
    corps = {"messages": [{"role": "user",
                           "content": question}],
             "temperature": 0, "seed": 42,
             "max_tokens": 150}
    if contraint:  # sortie : JSON valide
        corps["response_format"] = {
            "type": "json_object"}

    reponse = httpx.post(URL, json=corps,
                         timeout=300)
    reponse.raise_for_status()
    choix = reponse.json()["choices"][0]
    return choix["message"]["content"]
