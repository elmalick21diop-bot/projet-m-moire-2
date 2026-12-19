"""API AgriSmart IA."""

import os
from contextlib import asynccontextmanager
from typing import Annotated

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
