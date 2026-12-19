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
│   ├── app/db.py       Parcelles enregistrées en base (SQLite ou Postgres)
│   ├── app/auth.py     Connexion par mot de passe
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
| `ADMIN_PASSWORD` | backend, mot de passe de modification | aucun |
| `DATABASE_URL` | backend, base Postgres | aucune : SQLite |
| `AGRISMART_DB` | backend, fichier de la base SQLite | `backend/agrismart.db` |
| `CORS_ORIGINS` | backend, origines séparées par des virgules | `http://localhost:3000` |

## Personnalisation

- Ville, saison, utilisateur, alertes : `backend/app/data.py`
- Couleurs : section `:root` de `frontend/app/globals.css`

## Connexion

Tout le monde peut consulter le tableau de bord. Les modifications demandent le mot de passe
défini dans `ADMIN_PASSWORD` (12 caractères au moins). En local, sans cette variable ni
`DATABASE_URL`, elles sont libres.

## Mise en ligne sur Vercel

`vercel.json` déclare deux services : `frontend`, public, et `backend`, joignable seulement
par le frontend. Le projet Vercel a besoin de deux variables :

- `DATABASE_URL` : créée automatiquement en ajoutant une base Postgres (Storage → Neon) ;
- `ADMIN_PASSWORD` : à saisir dans Settings → Environment Variables, type « Sensitive ».

Les tables et les quatre parcelles de démonstration sont créées au premier démarrage.

## État actuel

Les parcelles sont enregistrées en base ; on peut en ajouter, les modifier et les supprimer.
Les autres données sont fictives. Les entrées du menu changent seulement de surbrillance, et
les boutons « Exporter » et « Plein écran » n'ont pas encore d'action.

© 2025 AgriSmart IA — El Hadji Malick Diop
