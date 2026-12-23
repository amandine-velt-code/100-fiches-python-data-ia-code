import httpx
import pytest

import reessais
from reessais import lire

URL = "https://api.exemple.org/mesures"
VITE = {"Retry-After": "0"}  # pas d'attente


@pytest.mark.asyncio
async def test_503_429_puis_200(respx_mock):
    route = respx_mock.get(URL).mock(side_effect=[
        httpx.Response(503, headers=VITE),
        httpx.Response(429, headers=VITE),
        httpx.Response(200, json={"t": 1.8})])
    async with httpx.AsyncClient() as client:
        r = await lire(client, URL)
    assert r.json() == {"t": 1.8}
    assert route.call_count == 3



@pytest.mark.asyncio
async def test_404_sans_reessai(respx_mock):
    route = respx_mock.get(URL).respond(404)
    async with httpx.AsyncClient() as client:
        with pytest.raises(httpx.HTTPStatusError):
            await lire(client, URL)
    assert route.call_count == 1


@pytest.mark.asyncio
async def test_120_s_abandon(respx_mock):
    route = respx_mock.get(URL).respond(
        503, headers={"Retry-After": "120"})
    async with httpx.AsyncClient() as client:
        with pytest.raises(httpx.HTTPStatusError):
            await lire(client, URL)
    assert route.call_count == 1  # pas relancé


@pytest.mark.asyncio
async def test_4_coupures(respx_mock, monkeypatch):
    async def sans_attente(d):
        pass
    monkeypatch.setattr(reessais.asyncio, "sleep",
                        sans_attente)
    route = respx_mock.get(URL).mock(
        side_effect=httpx.ConnectError("coupure"))
    async with httpx.AsyncClient() as client:
        with pytest.raises(httpx.ConnectError):
            await lire(client, URL)
    assert route.call_count == 4
