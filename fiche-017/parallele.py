import asyncio
import os
import time

import httpx

STATIONS = ["Brest", "Colmar", "Dijon", "Lille",
            "Lyon", "Nice", "Pau", "Tours"]


async def lire(client, station, limite):
    async with limite:  # attend une place libre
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
        limite = asyncio.Semaphore(4)  # 4 au plus
        debut = time.perf_counter()

        async with (
            asyncio.timeout(30),  # 30 s maxi
            asyncio.TaskGroup() as groupe,
        ):
            taches = [
                groupe.create_task(
                    lire(client, station, limite))
                for station in STATIONS]

        duree = time.perf_counter() - debut

    print([t.result() for t in taches][:3])
    # durée variable : arrondie à 0,5 s près
    secondes = round(duree * 2) / 2
    print(f"8 requêtes en {secondes} s")


asyncio.run(main())
