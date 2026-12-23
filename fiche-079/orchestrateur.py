import asyncio, json
from anthropic import AsyncAnthropic
from commun import MODELE, PLAN, llm, noter, bilan
from donnees import BILAN, CONTEXTE
PLANIFIER = "Découpe en sous-tâches. Liste JSON."
TRAVAILLER = "Traite la sous-tâche en une phrase."
ASSEMBLER = "Assemble ces réponses en un bilan."
aclient = AsyncAnthropic()  # client asynchrone
LIMITE = asyncio.Semaphore(4)  # appels simultanés
async def travailleur(tache):
    async with LIMITE:
        rep = await aclient.messages.create(
            model=MODELE, max_tokens=16000,
            system=TRAVAILLER, messages=[{
                "role": "user",
                "content": f"{CONTEXTE}\n{tache}"}])
    return noter(rep)
async def lancer(taches):  # seul passage async
    return await asyncio.gather(  # en parallèle
        *(travailleur(t) for t in taches))
plan = llm(PLANIFIER, BILAN, PLAN)  # JSON imposé
taches = json.loads(plan)["taches"][:5]
print(len(taches), "sous-tâches")
res = asyncio.run(lancer(taches))
print(llm(ASSEMBLER, "\n".join(res)))
bilan("Orchestrateur")
