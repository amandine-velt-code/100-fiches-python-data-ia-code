import logging

log = logging.getLogger(__name__)
FORMAT = "%(asctime)s %(levelname)s %(message)s"


def lire_hauteur(texte):
    try:
        return float(texte)
    except ValueError:
        log.warning("valeur ignorée : %r", texte)
        return None


if __name__ == "__main__":
    # Réglage une seule fois, dans le script lancé
    logging.basicConfig(
        level=logging.INFO,
        format=FORMAT,
        datefmt="%H:%M:%S",
    )
    valeurs = ["42.5", "NA", "38"]
    log.info("lecture de %d valeurs", len(valeurs))
    h = [lire_hauteur(v) for v in valeurs]
    log.debug("hauteurs : %s", h)  # niveau < INFO
    ok = [x for x in h if x is not None]
    log.info("%d valeurs valides", len(ok))
