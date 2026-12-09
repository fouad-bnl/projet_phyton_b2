import pandas as pd
COLONNES_OBLIGATOIRES = [
    "technicien", "adresse", "ville", "code_postal",
    "type", "duree_minutes", "date",
]
COLONNES_NUMERIQUES = ["duree_minutes"]
MOTIF_ADRESSE = r"\d+\s+\S.*"
MOTIF_CODE_POSTAL = r"\d{5}"
def charger_csv(chemin):
    return pd.read_csv(chemin, dtype={"code_postal": str}, keep_default_na=False)
def explorer(df):
    text = df.astype(str).apply(lambda colonne: colonne.str.strip())
    non_numeriques = []
    for colonne in COLONNES_NUMERIQUES:
        if not pd.api.types.is_numeric_dtype(df[colonne]):
            non_numeriques.append(colonne )
    return {
        "forme": df.shape,
        "colonnes": list(df.columns),
        "types": df.dtypes.astype(str).to_dict(),
        "manquants": (text == "").sum().to_dict(),
        "non_numeriques": non_numeriques
    }
def ecarter(df, masque, motif, rejets):
    rejets[motif] = int(masque.sum())
    return df[~masque].copy()
def normaliser(df):
    propre = df.astype(str)
    for colonne in propre.columns:
        propre[colonne] = propre[colonne].str.strip()
    propre["technicien"] = propre["technicien"].str.title()
    propre["ville"] = propre["ville"].str.title()
    return propre
def retirer_vides(df, rejets):
    masque = (df == "").all(axis=1)
    df = ecarter(df, masque, "ligne_vide", rejets)
    masque = (df[COLONNES_OBLIGATOIRES] == "").any(axis=1)
    return ecarter(df, masque, "champ_vide", rejets)
def valider_adresse_et_code_postal(df, rejets):
    masque = ~df["adresse"].str.fullmatch(MOTIF_ADRESSE)
    df = ecarter(df, masque, "adresse_illisible", rejets)
    masque = ~df["code_postal"].str.fullmatch(MOTIF_CODE_POSTAL)
    return ecarter(df, masque, "code_postal", rejets)
def valider_duree(df, rejets):
    duree = pd.to_numeric(df["duree_minutes"], errors="coerce")
    df = ecarter(df, duree.isna(), "duree_illisible", rejets)
    duree = pd.to_numeric(df["duree_minutes"])
    masque = (duree <= 0) | (duree % 1 != 0)
    df = ecarter(df, masque, "duree_invalide", rejets)
    df["duree_minutes"] = pd.to_numeric(df["duree_minutes"]).astype(int)
    return df
def retirer_doublons(df, rejets):
    masque = df.duplicated(keep="first")
    return ecarter(df, masque, "doublon", rejets)
def nettoyer(df):
    rejets = {}
    propre = normaliser(df)
    propre = retirer_vides(propre, rejets)
    propre = valider_adresse_et_code_postal(propre, rejets)
    propre = valider_duree(propre, rejets)
    propre = retirer_doublons(propre, rejets)
    return propre.reset_index(drop=True), rejets
if __name__ == "__main__":
    brut = charger_csv("donnees.csv")
    print(explorer(brut))
    donnees, compteurs = nettoyer(brut)
    print(len(donnees), "lignes retenues")
    print(compteurs)