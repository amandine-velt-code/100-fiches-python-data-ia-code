from pydantic import SecretStr
from pydantic_settings import (BaseSettings,
                               SettingsConfigDict)


class Reglages(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=".env", extra="ignore",
        env_ignore_empty=True)  # vide = absent
    anthropic_api_key: SecretStr  # obligatoire
    dossier_donnees: str = "donnees"
    seuil: float = 0.05         # converti


r = Reglages()
print(r.seuil * 2)              # un float : 0.02
print(r.dossier_donnees)        # lu dans le .env
print(r.anthropic_api_key)      # clé masquée
print(r.anthropic_api_key.get_secret_value()[:3])
