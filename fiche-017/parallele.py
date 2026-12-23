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
        limite = asyncio.Semaphore(4)
        t0 = time.perf_counter()
        for s in STATIONS:  # l'une après l'autre
            await lire(client, s, limite)
        t1 = time.perf_counter()
        async with asyncio.timeout(30):  # 30 s maxi
            async with asyncio.TaskGroup() as tg:
                ts = [tg.create_task(
                    lire(client, s, limite))
                    for s in STATIONS]  # 4 au plus
        t2 = time.perf_counter()
        print([t.result() for t in ts][:3])
    # durées variables : arrondies à 0,5 s près
    print(round((t1 - t0) * 2) / 2, "s, puis",
          round((t2 - t1) * 2) / 2, "s")


asyncio.run(main())
