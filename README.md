# AgriSmart IA

Agriculture intelligente avec agents IA — tableau de bord Next.js et API FastAPI.

**Porteur :** El Hadji Malick Diop (ETSE3)

## Structure

```
agrismart-app/
├── backend/            API FastAPI
│   ├── app/main.py     Routes
│   ├── app/schemas.py  Modèles de réponse
│   ├── app/data.py     Données de démonstration
│   ├── app/db.py       Parcelles enregistrées dans SQLite
│   └── tests/
├── frontend/           Application Next.js (TypeScript)
│   ├── app/            Page, mise en page, styles
│   ├── components/     Widgets du tableau de bord
│   └── lib/api.ts      Types et appel à l'API
└── index.html, css/, js/   Maquette HTML d'origine
```

## Prérequis

- Python 3.11 ou plus
- Node.js 20.9 ou plus

## Lancer le backend

```powershell
cd backend
python -m venv .venv
.venv\Scripts\python -m pip install -r requirements.txt
.venv\Scripts\python -m uvicorn app.main:app --reload
```

API : http://127.0.0.1:8000 — documentation interactive : http://127.0.0.1:8000/docs

Tests : `.venv\Scripts\python -m unittest`

## Lancer le frontend

Dans un second terminal :

```powershell
cd frontend
npm install
npm run dev
```

Application : http://localhost:3000

## Configuration

| Variable | Service | Défaut |
| --- | --- | --- |
| `API_URL` | frontend (`.env.local`) | `http://127.0.0.1:8000` |
| `AGRISMART_DB` | backend, fichier de la base SQLite | `backend/agrismart.db` |
| `CORS_ORIGINS` | backend, origines séparées par des virgules | `http://localhost:3000` |

## Personnalisation

- Ville, saison, utilisateur, alertes : `backend/app/data.py`
- Couleurs : section `:root` de `frontend/app/globals.css`

## État actuel

Les parcelles sont enregistrées dans une base SQLite, créée au premier lancement avec quatre
parcelles de démonstration ; on peut en ajouter, les modifier et les supprimer depuis la
carte. Les autres données sont fictives. Les entrées du menu changent
seulement de surbrillance, et les boutons « Exporter » et « Plein écran » n'ont pas encore
d'action. L'API n'a pas d'authentification : ne pas l'exposer sur Internet en l'état.

© 2025 AgriSmart IA — El Hadji Malick Diop
