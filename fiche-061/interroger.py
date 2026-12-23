import httpx

for plant in [{"humidite": 82, "temp": 25,
               "cepage": "pinot"},     # correct
              {"humidite": 140, "temp": 25,
               "cepage": "gamay"}]:    # invalide
    r = httpx.post("http://127.0.0.1:8861",
                   json=plant, timeout=5)
    rep = r.json()
    if r.status_code == 422:  # champs, messages
        champs = ", ".join(e[0] for e in rep)
        rep = champs + "".join(f"\n  {e[-1]}"
                               for e in rep)
    print(r.status_code, rep)
