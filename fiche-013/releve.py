from dataclasses import asdict, dataclass, field


@dataclass
class Releve:
    code: str          # sans défaut : obligatoire
    hauteur: float
    notes: list[str] = field(default_factory=list)

    def en_metres(self):
        return self.hauteur / 100


r1 = Releve("P01", 42.5)
r2 = Releve("P02", 38.0, ["jaunit"])
r1.notes.append("RAS")
print(r1)                     # __repr__ fourni
# == compare champ par champ (__eq__)
print(r1 == Releve("P01", 42.5, ["RAS"]))
print(r2.en_metres())

# Trier selon un attribut (lambda : fiche 9)
tries = sorted([r1, r2], key=lambda r: r.hauteur)
print([r.code for r in tries])
print(asdict(r2))  # dict -> JSON (fiche 11)


@dataclass(frozen=True)  # champs non réaffectables
class Parcelle:
    nom: str
    surface_m2: float


a = Parcelle("Nord", 120.0)
try:
    a.surface_m2 = 0
except AttributeError as e:   # FrozenInstanceError
    print(type(e).__name__)
