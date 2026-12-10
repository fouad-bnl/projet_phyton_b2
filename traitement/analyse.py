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
    lon_prec = ordonne.groupby("technicien")["longitude"].shift(1)     lat = ordonne["latitude"].to_numpy()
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