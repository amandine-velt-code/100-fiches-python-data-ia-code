import asyncio
import random

import httpx

PASSAGERES = {429, 500, 502, 503, 504}
PLAFOND = 60  # attente maximale acceptée (s)


async def lire(client, url, essais=4, base=0.5):
    for essai in range(essais):
        try:
            r = await client.get(url)
        except httpx.TransportError:  # réseau
            if essai == essais - 1:
                raise
            demande = None
        else:
            if (r.status_code not in PASSAGERES
                    or essai == essais - 1):
                r.raise_for_status()  # hors 2xx
                return r
            demande = r.headers.get("Retry-After")

        if demande and demande.isdecimal():
            attente = int(demande)  # en secondes
            if attente > PLAFOND:  # trop long
                r.raise_for_status()  # abandon
        else:  # absent ou date : 0,5 ; 1 ; 2 s…
            attente = base * 2 ** essai
            attente *= random.uniform(1, 2)  # aléa
        await asyncio.sleep(attente)
