import pandas as pd
import requests

from traitement.lecture import ecarter

URL_API = "https://api-adresse.data.gouv.fr/search/"
SEUIL_SCORE = 0.5


def geocoder_adresse(adresse, code_postal):
    """Renvoie latitude, longitude et score pour une adresse, ou None."""
    parametres = {"q": adresse, "postcode": code_postal, "limit": 1}

    try:
        reponse = requests.get(URL_API, params=parametres, timeout=5)
    except requests.RequestException:
        return None

    if reponse.status_code != 200:
        return None

    resultats = reponse.json().get("features", [])
    if not resultats:
        return None

    meilleur = resultats[0]
    longitude, latitude = meilleur["geometry"]["coordinates"]

    return {
        "latitude": latitude,
        "longitude": longitude,
        "score": meilleur["properties"]["score"],
    }


def geocoder(df):
    """Ajoute latitude, longitude et score. Renvoie aussi le nombre d'appels."""
    cache = {}

    for adresse, code_postal in zip(df["adresse"], df["code_postal"]):
        cle = (adresse, code_postal)
        if cle not in cache:
            cache[cle] = geocoder_adresse(adresse, code_postal)

    enrichi = df.copy()
    cles = list(zip(enrichi["adresse"], enrichi["code_postal"]))

    for champ in ["latitude", "longitude", "score"]:
        valeurs = [cache[cle][champ] if cache[cle] else None for cle in cles]
        enrichi[champ] = pd.Series(valeurs, index=enrichi.index, dtype="float64")

    return enrichi, len(cache)


def filtrer_geocodage(df, rejets):
    """Retire les adresses introuvables ou dont le score est inférieur à 0,5."""
    df = ecarter(df, df["score"].isna(), "adresse_non_trouvee", rejets)
    df = ecarter(df, df["score"] < SEUIL_SCORE, "score_faible", rejets)
    return df.reset_index(drop=True)


if __name__ == "__main__":
    print(geocoder_adresse("24 place de la Mairie", "67000"))
    print(geocoder_adresse("adresse fantaisiste", "35000"))
