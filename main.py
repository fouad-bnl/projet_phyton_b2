
"""Point d'entrée : lance la chaîne complète et affiche le bilan."""

from traitement.lecture import charger_csv, explorer, nettoyer
from traitement.enrichissement import geocoder, filtrer_geocodage
from traitement.analyse import ajouter_distances, analyser
from traitement.export import ecrire_csv, ecrire_json

SOURCE = "donnees.csv"


def afficher_exploration(infos):
    """Affiche la forme, les types et les valeurs manquantes."""
    print("=== Exploration ===")
    print(f"Forme : {infos['forme'][0]} lignes x {infos['forme'][1]} colonnes")
    print("Types :", infos["types"])
    print("Valeurs manquantes :", infos["manquants"])
    print("Colonnes qui devraient être numériques :", infos["non_numeriques"])


def afficher_bilan(bilan):
    """Affiche le bilan du nettoyage et du géocodage."""
    rejetees = sum(bilan["rejets"].values())
    taux = rejetees / bilan["lignes_lues"] * 100

    print("\n=== Bilan ===")
    print(f"Lignes lues     : {bilan['lignes_lues']}")
    print(f"Lignes retenues : {bilan['lignes_retenues']}")
    print(f"Lignes rejetées : {rejetees} ({taux:.1f} %)")

    for motif, nombre in bilan["rejets"].items():
        print(f"  - {motif:<20} {nombre}")

    print(f"Appels API      : {bilan['appels_api']}")


def afficher_resultats(resultats):
    """Affiche les résultats de l'analyse."""
    print("\n=== Par technicien ===")

    for ligne in resultats["par_technicien"]:
        print(
            f"  {ligne['technicien']:<11} "
            f"{ligne['nb_interventions']:>3} interv. "
            f"{ligne['duree_totale'] / 60:>6.1f} h "
            f"{ligne['km_parcourus']:>8.1f} km"
        )

    print("\n=== Par type d'intervention ===")

    for ligne in resultats["par_type"]:
        print(
            f"  {ligne['type']:<16} "
            f"{ligne['nb_interventions']:>3} interv. "
            f"{ligne['duree_totale'] / 60:>6.1f} h"
        )

    durees = resultats["durees"]

    if durees:
        print(
            f"\nDurée moyenne : {durees['duree_moyenne']} min, "
            f"écart-type : {durees['ecart_type']} min"
        )

    print("\n=== Top 5 des kilomètres parcourus ===")

    for rang, ligne in enumerate(resultats["top5_km"], start=1):
        print(
            f"  {rang}. {ligne['technicien']:<11} "
            f"{ligne['km_parcourus']:>8.1f} km"
        )

    q7 = resultats["question_7"]

    if q7:
        reponse = "oui" if q7["meme_technicien"] else "non"
        print(
            f"\nPlus de km : {q7['plus_de_km']} ; "
            f"plus longtemps : {q7['plus_longtemps']} ; "
            f"même technicien : {reponse}"
        )


def main():
    """Lit, nettoie, géocode, analyse, exporte puis affiche."""

    brut = charger_csv(SOURCE)

    afficher_exploration(explorer(brut))

    propre, rejets = nettoyer(brut)

    geocode, nb_appels = geocoder(propre)

    final = filtrer_geocodage(geocode, rejets)

    final = ajouter_distances(final)

    resultats = analyser(final)

    bilan = {
        "source": SOURCE,
        "lignes_lues": len(brut),
        "lignes_retenues": len(final),
        "rejets": rejets,
        "appels_api": nb_appels,
        "resultats": resultats,
    }

    ecrire_csv(final, "rapport.csv")
    ecrire_json(bilan, "rapport.json")

    afficher_bilan(bilan)

    if final.empty:
        print(
            "Attention : aucune adresse géocodée. "
            "Vérifiez la connexion internet."
        )

    afficher_resultats(resultats)

    print("\nFichiers écrits : rapport.csv, rapport.json")


if __name__ == "__main__":
    main()
