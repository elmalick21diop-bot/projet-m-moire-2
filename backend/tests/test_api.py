import os
import tempfile
import unittest
from pathlib import Path

from fastapi.testclient import TestClient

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
        self.addCleanup(os.environ.pop, "AGRISMART_DB", None)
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
        self.assertEqual([s["valeur"] for s in stats], ["4", "5/5", "3", "+28%"])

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


if __name__ == "__main__":
    unittest.main()
