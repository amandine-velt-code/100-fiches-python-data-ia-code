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
    r = httpx.post(URL, json=corps, timeout=300)
    r.raise_for_status()
    rep = r.json()["choices"][0]
    return rep["message"]["content"]
