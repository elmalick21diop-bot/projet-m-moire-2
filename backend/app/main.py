"""API AgriSmart IA."""

import json
import os
import time
from contextlib import asynccontextmanager
from typing import Annotated

from pathlib import Path

import httpx
from fastapi import Depends, FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware

from . import auth, data, db, schemas

PROTEGEE = [Depends(auth.exiger_connexion)]


@asynccontextmanager
async def lifespan(_: FastAPI):
    db.initialiser()
    yield


app = FastAPI(title="AgriSmart IA", version="1.0.0", lifespan=lifespan)

app.add_middleware(
    CORSMiddleware,
    allow_origins=os.getenv("CORS_ORIGINS", "http://localhost:3000").split(","),
    allow_methods=["GET", "POST", "PUT", "DELETE"],
    allow_headers=["Authorization", "Content-Type"],
)


@app.get("/api/health")
def health() -> dict[str, str]:
    return {"status": "ok"}


@app.post("/api/connexion")
def connexion(corps: schemas.MotDePasse) -> schemas.Jeton:
    return schemas.Jeton(jeton=auth.ouvrir_session(corps.mot_de_passe))


@app.get("/api/session")
def session(connecte: Annotated[bool, Depends(auth.est_connecte)]) -> schemas.Session:
    return schemas.Session(connexion_requise=auth.connexion_requise(), connecte=connecte)


@app.get("/api/dashboard")
def dashboard() -> schemas.Dashboard:
    """Toutes les données du tableau de bord en un seul appel."""
    parcelles = db.lister_parcelles()
    return schemas.Dashboard(
        exploitation=data.EXPLOITATION,
        utilisateur=data.UTILISATEUR,
        stats=data.calculer_stats(len(parcelles), db.compter_ajouts_du_mois()),
        agents=data.AGENTS,
        parcelles=parcelles,
        meteo=data.METEO,
        alertes=data.ALERTES,
        calendrier=data.CALENDRIER,
        risques=data.RISQUES,
        temperatures=data.TEMPERATURES,
        sol=data.SOL,
        recommandations=data.RECOMMANDATIONS,
    )


@app.get("/api/agents")
def agents() -> list[schemas.Agent]:
    return data.AGENTS


@app.get("/api/parcelles")
def parcelles() -> list[schemas.Parcelle]:
    return db.lister_parcelles()


@app.post("/api/parcelles", status_code=201, dependencies=PROTEGEE)
def creer_parcelle(parcelle: schemas.ParcelleCreation) -> schemas.Parcelle:
    try:
        return db.creer_parcelle(parcelle)
    except db.NomDejaUtilise:
        raise HTTPException(409, "Une parcelle porte déjà ce nom.")


@app.put("/api/parcelles/{parcelle_id}", dependencies=PROTEGEE)
def modifier_parcelle(
    parcelle_id: int, parcelle: schemas.ParcelleCreation
) -> schemas.Parcelle:
    try:
        modifiee = db.modifier_parcelle(parcelle_id, parcelle)
    except db.NomDejaUtilise:
        raise HTTPException(409, "Une parcelle porte déjà ce nom.")
    if modifiee is None:
        raise HTTPException(404, "Parcelle introuvable.")
    return modifiee


@app.delete("/api/parcelles/{parcelle_id}", status_code=204, dependencies=PROTEGEE)
def supprimer_parcelle(parcelle_id: int) -> None:
    if not db.supprimer_parcelle(parcelle_id):
        raise HTTPException(404, "Parcelle introuvable.")


@app.get("/api/meteo")
def meteo() -> schemas.Meteo:
    return data.METEO


@app.get("/api/temperatures")
def temperatures() -> list[schemas.TemperatureJour]:
    return data.TEMPERATURES


@app.get("/api/alertes")
def alertes() -> list[schemas.Alerte]:
    return data.ALERTES


@app.get("/api/calendrier")
def calendrier() -> schemas.Calendrier:
    return data.CALENDRIER


@app.get("/api/risques")
def risques() -> schemas.Risques:
    return data.RISQUES


@app.get("/api/sol")
def sol() -> list[schemas.MesureSol]:
    return data.SOL


@app.get("/api/recommandations")
def recommandations() -> list[schemas.Recommandation]:
    return data.RECOMMANDATIONS


# --- Site vitrine et assistant : régions, météo réelle, base de connaissances, contacts ---

REGIONS: dict[str, tuple[float, float]] = {
    "Kaolack": (14.152, -16.073), "Thiès": (14.791, -16.926), "Saint-Louis": (16.026, -16.489),
    "Ziguinchor": (12.583, -16.272), "Louga": (15.619, -16.226), "Fatick": (14.339, -16.411),
    "Kaffrine": (14.106, -15.551), "Diourbel": (14.655, -16.231), "Tambacounda": (13.770, -13.667),
    "Kolda": (12.883, -14.950), "Matam": (15.655, -13.255), "Sédhiou": (12.708, -15.557),
    "Kédougou": (12.557, -12.174), "Dakar": (14.716, -17.467),
}
FICHES: list[dict] = json.loads((Path(__file__).parent / "fiches.json").read_text(encoding="utf-8"))
_CACHE_METEO: dict[str, tuple[float, dict]] = {}


@app.get("/api/regions")
def regions() -> list[dict]:
    return [{"nom": n, "lat": lat, "lon": lon} for n, (lat, lon) in REGIONS.items()]


@app.get("/api/meteo/reelle")
async def meteo_reelle(region: str = "Kaolack") -> dict:
    """Prévisions réelles à 7 jours (Open-Meteo), mises en cache 30 minutes."""
    if region not in REGIONS:
        raise HTTPException(404, "Région inconnue.")
    if (hit := _CACHE_METEO.get(region)) and time.time() - hit[0] < 1800:
        return hit[1]
    lat, lon = REGIONS[region]
    params = {
        "latitude": lat, "longitude": lon, "timezone": "Africa/Dakar", "forecast_days": 7,
        "current": "temperature_2m,relative_humidity_2m,wind_speed_10m,weather_code",
        "daily": "temperature_2m_max,temperature_2m_min,precipitation_sum,"
                 "precipitation_probability_max,et0_fao_evapotranspiration",
    }
    try:
        async with httpx.AsyncClient(timeout=10) as client:
            r = await client.get("https://api.open-meteo.com/v1/forecast", params=params)
            r.raise_for_status()
    except httpx.HTTPError as erreur:
        raise HTTPException(503, "Service météo indisponible.") from erreur
    resultat = {"region": region, "source": "Open-Meteo", **r.json()}
    _CACHE_METEO[region] = (time.time(), resultat)
    return resultat


@app.get("/api/fiches")
def fiches(q: str | None = None) -> list[dict]:
    """Base de connaissances de l'assistant : 110 fiches (cultures, thèmes, application)."""
    if not q:
        return FICHES
    q = q.lower()
    return [f for f in FICHES if q in f["titre"].lower() or q in f["text"].lower()]


@app.get("/api/fiches/{fiche_id}")
def fiche(fiche_id: str) -> dict:
    for f in FICHES:
        if f["id"] == fiche_id:
            return f
    raise HTTPException(404, "Fiche introuvable.")


@app.post("/api/contact", status_code=201)
def contact(c: schemas.DemandeContact) -> dict:
    if not db.est_durable():
        raise HTTPException(503, "Demandes indisponibles : aucune base de données configurée.")
    return {"ok": True, "id": db.enregistrer_contact(c.nom, c.tel, c.type, c.msg)}


@app.get("/api/contacts", dependencies=PROTEGEE)
def contacts() -> list[dict]:
    return db.lister_contacts()
