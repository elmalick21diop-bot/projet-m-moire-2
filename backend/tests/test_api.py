import os
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from fastapi.testclient import TestClient

from app import auth, db
from app.main import app

NOUVELLE = {"nom": " Parcelle E ", "culture": "Niébé", "carte_x": 25, "carte_y": 75}

RESSOURCES = (
    "agents",
    "parcelles",
    "meteo",
    "temperatures",
    "alertes",
    "calendrier",
    "risques",
    "sol",
    "recommandations",
)


class ApiTest(unittest.TestCase):
    def setUp(self):
        # Chaque test part d'une base neuve, distincte de celle de l'application.
        dossier = tempfile.TemporaryDirectory()
        self.addCleanup(dossier.cleanup)
        self.enterContext(patch.dict(os.environ))
        for nom in ("ADMIN_PASSWORD", "DATABASE_URL", "VERCEL", "FASTAPICLOUD_DEPLOYMENT_ID"):
            os.environ.pop(nom, None)
        os.environ["AGRISMART_DB"] = str(Path(dossier.name) / "test.db")
        self.client = self.enterContext(TestClient(app))

    def test_health(self):
        self.assertEqual(self.client.get("/api/health").json(), {"status": "ok"})

    def test_dashboard_coherent_avec_les_ressources(self):
        reponse = self.client.get("/api/dashboard")
        self.assertEqual(reponse.status_code, 200)
        dashboard = reponse.json()
        for nom in RESSOURCES:
            with self.subTest(nom):
                ressource = self.client.get(f"/api/{nom}")
                self.assertEqual(ressource.status_code, 200)
                self.assertEqual(ressource.json(), dashboard[nom])

    def test_stats(self):
        stats = self.client.get("/api/dashboard").json()["stats"]
        self.assertEqual([s["valeur"] for s in stats], ["4", "3/3", "3"])

    def test_cors(self):
        origine = "http://localhost:3000"
        reponse = self.client.get("/api/health", headers={"Origin": origine})
        self.assertEqual(reponse.headers["access-control-allow-origin"], origine)

    def test_creation_parcelle(self):
        reponse = self.client.post("/api/parcelles", json=NOUVELLE)
        self.assertEqual(reponse.status_code, 201)
        creee = reponse.json()
        self.assertEqual(creee["nom"], "Parcelle E")
        self.assertEqual(creee["niveau"], "succes")

        with TestClient(app) as redemarre:  # conservée après un redémarrage
            dashboard = redemarre.get("/api/dashboard").json()
        self.assertEqual(dashboard["parcelles"][-1], creee)
        self.assertEqual(len(dashboard["parcelles"]), 5)
        self.assertEqual(dashboard["stats"][0]["valeur"], "5")
        self.assertEqual(dashboard["stats"][0]["tendance"], "↑ +1 ce mois")

    def test_creation_refusee(self):
        doublon = self.client.post("/api/parcelles", json={**NOUVELLE, "nom": "parcelle a"})
        self.assertEqual(doublon.status_code, 409)
        for champ, valeur in (("nom", "  "), ("culture", ""), ("carte_x", 101), ("carte_y", -1)):
            with self.subTest(champ):
                reponse = self.client.post("/api/parcelles", json={**NOUVELLE, champ: valeur})
                self.assertEqual(reponse.status_code, 422)
        self.assertEqual(len(self.client.get("/api/parcelles").json()), 4)

    def test_modification(self):
        avant = self.client.get("/api/parcelles").json()
        cible = avant[1]
        url = f"/api/parcelles/{cible['id']}"

        reponse = self.client.put(url, json=NOUVELLE)
        self.assertEqual(reponse.status_code, 200)
        attendue = {**NOUVELLE, "nom": "Parcelle E", "id": cible["id"], "niveau": "alerte"}
        self.assertEqual(reponse.json(), attendue)
        # Les autres parcelles ne bougent pas.
        self.assertEqual(
            self.client.get("/api/parcelles").json(), [avant[0], attendue, *avant[2:]]
        )

        # Garder son propre nom est permis, prendre celui d'une autre non.
        self.assertEqual(self.client.put(url, json=NOUVELLE).status_code, 200)
        doublon = self.client.put(url, json={**NOUVELLE, "nom": "Parcelle A"})
        self.assertEqual(doublon.status_code, 409)
        self.assertEqual(self.client.put(url, json={**NOUVELLE, "nom": ""}).status_code, 422)
        self.assertEqual(self.client.put("/api/parcelles/999", json=NOUVELLE).status_code, 404)

    def test_suppression(self):
        avant = self.client.get("/api/parcelles").json()
        url = f"/api/parcelles/{avant[0]['id']}"
        self.assertEqual(self.client.delete(url).status_code, 204)
        self.assertEqual(self.client.get("/api/parcelles").json(), avant[1:])
        self.assertEqual(self.client.delete(url).status_code, 404)

    def test_base_videe_reste_vide_au_redemarrage(self):
        for p in self.client.get("/api/parcelles").json():
            self.client.delete(f"/api/parcelles/{p['id']}")
        with TestClient(app) as redemarre:
            self.assertEqual(redemarre.get("/api/parcelles").json(), [])

    def modifications(self, **options):
        """Statuts des trois routes de modification."""
        url = "/api/parcelles/1"
        return [
            self.client.post("/api/parcelles", json=NOUVELLE, **options).status_code,
            self.client.put(url, json={**NOUVELLE, "nom": "Autre"}, **options).status_code,
            self.client.delete(url, **options).status_code,
        ]

    def connecter(self, mot_de_passe):
        return self.client.post("/api/connexion", json={"mot_de_passe": mot_de_passe})

    def test_local_sans_mot_de_passe(self):
        self.assertEqual(
            self.client.get("/api/session").json(),
            {"connexion_requise": False, "connecte": True},
        )

    def test_connexion(self):
        os.environ["ADMIN_PASSWORD"] = "mot-de-passe-de-test"
        self.assertEqual(self.client.get("/api/dashboard").status_code, 200)
        self.assertEqual(self.modifications(), [401] * 3)
        self.assertEqual(self.connecter("mauvais").status_code, 401)

        jeton = self.connecter("mot-de-passe-de-test").json()["jeton"]
        entete = {"Authorization": f"Bearer {jeton}"}
        self.assertEqual(
            self.client.get("/api/session", headers=entete).json(),
            {"connexion_requise": True, "connecte": True},
        )
        self.assertEqual(self.modifications(headers=entete), [201, 200, 204])

    def test_jetons_refuses(self):
        os.environ["ADMIN_PASSWORD"] = "mot-de-passe-de-test"
        jeton = self.connecter("mot-de-passe-de-test").json()["jeton"]
        expiration, signature = jeton.split(".")
        prolonge = f"{int(expiration) + 1}.{signature}"
        for faux in ("", "x", ".", "1.", prolonge, jeton[:-1], "\u00b2.x".encode().decode("latin-1")):
            with self.subTest(faux):
                entete = {"Authorization": f"Bearer {faux}".encode("latin-1")}
                self.assertEqual(self.modifications(headers=entete), [401] * 3)

        entete = {"Authorization": f"Bearer {jeton}"}
        with patch.object(auth.time, "time", return_value=int(expiration) + 1):
            self.assertEqual(self.modifications(headers=entete), [401] * 3)
        os.environ["ADMIN_PASSWORD"] = "un-autre-mot-de-passe"
        self.assertEqual(self.modifications(headers=entete), [401] * 3)

    def test_heberge_sans_mot_de_passe_reste_ferme(self):
        # La base est déjà ouverte : seul le contrôle d'accès change ici.
        for mot_de_passe in ("", "court"):
            with self.subTest(mot_de_passe), patch.object(
                auth, "connexion_requise", return_value=True
            ):
                os.environ["ADMIN_PASSWORD"] = mot_de_passe
                self.assertEqual(self.modifications(), [401] * 3)
                self.assertEqual(self.connecter(mot_de_passe).status_code, 503)
        os.environ["ADMIN_PASSWORD"] = ""
        for nom in ("DATABASE_URL", "VERCEL", "FASTAPICLOUD_DEPLOYMENT_ID"):
            with self.subTest(nom), patch.dict(os.environ, {nom: "1"}):
                self.assertTrue(auth.connexion_requise())

    def test_heberge_sans_base_est_en_lecture_seule(self):
        os.environ["FASTAPICLOUD_DEPLOYMENT_ID"] = "test"
        os.environ["ADMIN_PASSWORD"] = "mot-de-passe-de-test"
        with tempfile.TemporaryDirectory() as dossier, patch.object(
            db.tempfile, "gettempdir", return_value=dossier
        ), TestClient(app) as client:
            self.assertEqual(len(client.get("/api/dashboard").json()["parcelles"]), 4)
            self.assertEqual(self.connecter("mot-de-passe-de-test").status_code, 503)
            self.assertEqual(self.modifications(), [401] * 3)
            # Une demande qui serait perdue est refusée, jamais confirmée.
            demande = {"nom": "Awa Ndiaye", "tel": "770000000"}
            self.assertEqual(client.post("/api/contact", json=demande).status_code, 503)


    # --- Site vitrine et assistant ---

    def test_regions(self):
        self.assertEqual(len(self.client.get("/api/regions").json()), 14)

    def test_fiches(self):
        self.assertEqual(len(self.client.get("/api/fiches").json()), 110)
        self.assertEqual(self.client.get("/api/fiches/mil.semis").json()["id"], "mil.semis")
        self.assertEqual(self.client.get("/api/fiches/inconnue").status_code, 404)
        self.assertTrue(self.client.get("/api/fiches", params={"q": "striga"}).json())

    def test_meteo_reelle_region_inconnue(self):
        self.assertEqual(self.client.get("/api/meteo/reelle", params={"region": "Paris"}).status_code, 404)

    def test_contact(self):
        demande = {"nom": " Awa Ndiaye ", "tel": "77 000 00 00", "type": "Producteur", "msg": "Bonjour"}
        reponse = self.client.post("/api/contact", json=demande)
        self.assertEqual(reponse.status_code, 201)
        self.assertEqual(self.client.post("/api/contact", json={"nom": "A", "tel": "1"}).status_code, 422)
        self.assertEqual(self.client.post("/api/contact", json={**demande, "type": "Pirate"}).status_code, 422)

    def test_contacts_proteges(self):
        os.environ["ADMIN_PASSWORD"] = "mot-de-passe-de-test"
        self.client.post("/api/contact", json={"nom": "Awa Ndiaye", "tel": "770000000"})
        self.assertEqual(self.client.get("/api/contacts").status_code, 401)
        jeton = self.connecter("mot-de-passe-de-test").json()["jeton"]
        liste = self.client.get("/api/contacts", headers={"Authorization": f"Bearer {jeton}"}).json()
        self.assertEqual(liste[0]["nom"], "Awa Ndiaye")


if __name__ == "__main__":
    unittest.main()
