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
            ra = None
        else:
            if (r.status_code not in PASSAGERES
                    or essai == essais - 1):
                r.raise_for_status()  # hors 2xx
                return r
            ra = r.headers.get("Retry-After")
        if ra and ra.isdecimal():  # en secondes
            d = int(ra)
            if d > PLAFOND:  # trop long : abandon
                r.raise_for_status()
        else:  # absent ou date : 0,5 ; 1 ; 2 s…
            d = base * 2 ** essai
            d *= random.uniform(1, 2)  # aléa
        await asyncio.sleep(d)
