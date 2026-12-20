# AgriSmart IA

Agriculture intelligente avec agents IA — tableau de bord Next.js et API FastAPI.

**Porteur :** El Hadji Malick Diop (ETSE3)

## Pages du site

| Adresse | Contenu |
| --- | --- |
| `/` | Site vitrine + application complète (assistant vocal, parcelles, alertes, météo réelle) — fichier `frontend/public/agrismart.html` |
| `/tableau-de-bord` | Tableau de bord Next.js relié à l'API (parcelles en base de données) |
| `/api/...` | Relais vers l'API pour le site vitrine (santé, régions, météo réelle, fiches, contact) |

Comptes de démonstration de l'application complète : `admin` / `agri2025` et `malick` / `user2025`.

## Structure

```
agrismart-app/
├── backend/            API FastAPI
│   ├── app/main.py     Routes
│   ├── app/schemas.py  Modèles de réponse
│   ├── app/data.py     Données de démonstration
│   ├── app/db.py       Parcelles et demandes de contact en base (SQLite ou Postgres)
│   ├── app/fiches.json Base de connaissances de l'assistant (110 fiches)
│   ├── app/auth.py     Connexion par mot de passe
│   └── tests/
├── frontend/           Application Next.js (TypeScript)
│   ├── app/            Pages (tableau-de-bord/), relais api/, mise en page, styles
│   ├── public/         agrismart.html : site vitrine + application complète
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

## Mise en ligne

**Backend, sur FastAPI Cloud**, depuis le dossier `backend` :

```powershell
.venv\Scripts\fastapi login
.venv\Scripts\fastapi deploy
```

Puis, dans le tableau de bord de FastAPI Cloud, ajouter :

- `DATABASE_URL` : base Postgres, créée par l'intégration Neon ;
- `ADMIN_PASSWORD` : mot de passe de modification, marqué « Secret ».

Sans `DATABASE_URL`, l'API en ligne est en lecture seule, avec les données de démonstration.
Les tables et les quatre parcelles de démonstration sont créées au premier démarrage.

**Frontend, sur Vercel** : définir `API_URL` avec l'adresse du backend
(`https://….fastapicloud.dev`), puis redéployer.

## État actuel

Les parcelles sont enregistrées en base ; on peut en ajouter, les modifier et les supprimer.
Les autres données sont fictives. Les entrées du menu changent seulement de surbrillance, et
les boutons « Exporter » et « Plein écran » n'ont pas encore d'action.

© 2025 AgriSmart IA — El Hadji Malick Diop


## Nouvelles routes de l'API

| Route | Description |
| --- | --- |
| `GET /api/regions` | Les 14 régions du Sénégal et leurs coordonnées |
| `GET /api/meteo/reelle?region=Kaolack` | Prévisions réelles à 7 jours (Open-Meteo), cache 30 min |
| `GET /api/fiches?q=…` et `GET /api/fiches/{id}` | Base de connaissances de l'assistant |
| `POST /api/contact` | Demande envoyée depuis le formulaire du site, enregistrée en base |
| `GET /api/contacts` | Liste des demandes (connexion requise) |
