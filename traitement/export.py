import json

import numpy as np
import pandas as pd


def convertir(valeur):
    if isinstance(valeur, np.generic):
        return valeur.item()
    if valeur is pd.NA:
        return None
    raise TypeError(f"Type non convertible en JSON : {type(valeur)}")


def ecrire_csv(df, chemin):
    df.to_csv(chemin, index=False, encoding="utf-8")


def ecrire_json(bilan, chemin):
    with open(chemin, "w", encoding="utf-8") as fichier:
        json.dump(
            bilan,
            fichier,
            ensure_ascii=False,
            indent=2,
            default=convertir
        )


if __name__ == "__main__":
    exemple = {
        "nombre": np.int64(3),
        "decimal": np.float64(2.5),
        "vide": pd.NA
    }
    print(json.dumps(exemple, default=convertir))
