import numpy as np

RAYON_TERRE_KM = 6371


def haversine(lat1, lon1, lat2, lon2):
    phi1 = np.radians(lat1)
    phi2 = np.radians(lat2)
    dphi = np.radians(lat2 - lat1)
    dlambda = np.radians(lon2 - lon1)
    a = np.sin(dphi / 2) ** 2 + np.cos(phi1) * np.cos(phi2) * np.sin(dlambda / 2) ** 2
    return 2 * RAYON_TERRE_KM * np.arcsin(np.sqrt(a))


def ajouter_distances(df):
    ordonne = df.sort_values(["technicien", "date"], kind="stable").reset_index(drop=True)
    lat_prec = ordonne.groupby("technicien")["latitude"].shift(1)
    lon_prec = ordonne.groupby("technicien")["longitude"].shift(1)
    lat = ordonne["latitude"].to_numpy()
    lon = ordonne["longitude"].to_numpy()
    distances = haversine(lat_prec.to_numpy(), lon_prec.to_numpy(), lat, lon)
    ordonne["distance_km"] = np.round(np.nan_to_num(distances), 2)
    return ordonne


def par_technicien(df):
    tableau = (
        df.groupby("technicien")
        .agg(
            nb_interventions=("duree_minutes", "count"),
            duree_totale=("duree_minutes", "sum"),
            duree_moyenne=("duree_minutes", "mean"),
            km_parcourus=("distance_km", "sum"),
        )
        .sort_values("duree_totale", ascending=False)
        .reset_index()
    )
    return tableau.round(1)


def par_type(df):
    return (
        df.groupby("type")
        .agg(nb_interventions=("duree_minutes", "count"), duree_totale=("duree_minutes", "sum"))
        .sort_values("duree_totale", ascending=False)
        .reset_index()
    )


def stats_durees(df):
    durees = df["duree_minutes"].to_numpy()
    if len(durees) == 0:
        return None
    return {
        "duree_moyenne": round(float(np.mean(durees)), 1),
        "ecart_type": round(float(np.std(durees)), 1),
        "mediane": float(np.median(durees)),
        "nb_plus_de_2h": int(np.sum(durees > 120)),
    }


def question_7(tableau):
    if tableau.empty:
        return None
    plus_km = tableau.loc[tableau["km_parcourus"].idxmax(), "technicien"]
    plus_long = tableau.loc[tableau["duree_totale"].idxmax(), "technicien"]
    return {
        "plus_de_km": plus_km,
        "plus_longtemps": plus_long,
        "meme_technicien": bool(plus_km == plus_long),
    }


def analyser(df):
    tableau = par_technicien(df)
    top5 = tableau.sort_values("km_parcourus", ascending=False).head(5)
    return {
        "par_technicien": tableau.to_dict(orient="records"),
        "par_type": par_type(df).to_dict(orient="records"),
        "durees": stats_durees(df),
        "top5_km": top5[["technicien", "km_parcourus", "duree_totale"]].to_dict(orient="records"),
        "question_7": question_7(tableau),
    }


if __name__ == "__main__":
    print(round(float(haversine(48.8566, 2.3522, 45.7640, 4.8357)), 1))