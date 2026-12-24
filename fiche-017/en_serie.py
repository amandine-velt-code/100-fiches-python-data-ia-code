"""Fiche 17, dans le dépôt du code du livre :
les 8 requêtes l'une après l'autre, puis 4 à la
fois (durées du schéma de la page de gauche)."""
import asyncio
import os
import time

import httpx

STATIONS = ["Brest", "Colmar", "Dijon", "Lille",
            "Lyon", "Nice", "Pau", "Tours"]


async def lire(client, station, limite):
    async with limite:
        r = await client.get(
            "/mesures", params={"station": station})
        r.raise_for_status()
        return r.json()["temperature"]


async def main():
    cle = os.environ["METEO_CLE"]
    async with httpx.AsyncClient(
        base_url=os.environ["METEO_URL"],
        headers={"Authorization": f"Bearer {cle}"},
        timeout=httpx.Timeout(10, connect=3),
    ) as client:
        limite = asyncio.Semaphore(4)

        debut = time.perf_counter()
        for station in STATIONS:  # en série
            await lire(client, station, limite)
        en_serie = time.perf_counter() - debut

        debut = time.perf_counter()
        async with asyncio.TaskGroup() as groupe:
            for station in STATIONS:  # 4 au plus
                groupe.create_task(
                    lire(client, station, limite))
        en_parallele = time.perf_counter() - debut

    # durées variables : arrondies à 0,5 s près
    print(round(en_serie * 2) / 2, "s, puis",
          round(en_parallele * 2) / 2, "s")


asyncio.run(main())
