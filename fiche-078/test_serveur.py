import sys

import pytest
from fastmcp import Client
from fastmcp.client.transports import StdioTransport
from fastmcp.exceptions import ToolError

from serveur_labo import ICI, mcp

STDIO = StdioTransport(  # lance un sous-processus
    command=sys.executable,
    args=[str(ICI / "serveur_labo.py")])

@pytest.mark.asyncio  # test asynchrone
@pytest.mark.parametrize("cible", [mcp, STDIO],
                         ids=["memoire", "stdio"])
async def test_serveur(cible):
    async with Client(cible) as c:
        (t,) = await c.list_tools()  # vu du modèle
        r = await c.call_tool(
            "taux_echec", {"equipe": "Plantes"})
        with pytest.raises(ToolError):  # minuscule
            await c.call_tool(
                "taux_echec", {"equipe": "plantes"})
    assert t.input_schema["required"] == ["equipe"]
    assert r.data == "8.9 % (417 échantillons)"
