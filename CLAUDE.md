# AgriSmart IA — instructions pour Claude Code

Plateforme d'aide à la décision agricole (Sénégal, Afrique de l'Ouest) : projet de Master IA & Data Science (Groupe ISM) d'El Hadji Malick DIOP. Tout le texte visible par les utilisateurs est en **français**.

## Architecture

Deux services Vercel déclarés dans `vercel.json` :

| Dossier | Rôle |
| --- | --- |
| `frontend/` | Next.js 16 (App Router, TypeScript). **Lire `frontend/AGENTS.md`** : cette version de Next.js diffère de ce que tu connais, consulter `frontend/node_modules/next/dist/docs/` avant d'écrire du code. |
| `frontend/public/agrismart.html` | Page d'accueil `/` (réécriture dans `next.config.ts`) : site vitrine + application complète en un seul fichier HTML (assistant vocal, 110 fiches, parcelles, alertes, météo Open-Meteo). |
| `frontend/app/tableau-de-bord/` | Tableau de bord Next.js relié à l'API. |
| `frontend/app/api/[...chemin]/route.ts` | Relais des appels `/api/*` du site vitrine vers FastAPI (liste blanche de routes publiques). |
| `backend/` | API FastAPI (`app.main:app`), SQLAlchemy : Postgres si `DATABASE_URL`, sinon SQLite. |
| `backend/app/fiches.json` | Base de connaissances de l'assistant (110 fiches). |
| `index.html`, `css/`, `js/` | Maquette HTML d'origine, conservée pour mémoire. |

Le frontend appelle l'API via `API_URL` (liaison de service Vercel ; `http://127.0.0.1:8000` en local).

## Commandes

```bash
# Backend
cd backend && python -m venv .venv && .venv/bin/pip install -r requirements.txt
.venv/bin/python -m uvicorn app.main:app --reload        # http://127.0.0.1:8000/docs
.venv/bin/python -m unittest                            # tests (doivent tous passer)

# Frontend (second terminal)
cd frontend && npm install
npm run dev                                             # http://localhost:3000
npm run typecheck && npm run build                      # avant chaque commit
```

Sous Windows, remplacer `.venv/bin/` par `.venv\Scripts\`. `.claude/launch.json` lance les deux services.

## Règles du projet

- **Agents :** la plateforme compte **3 agents IA** (Météo-Climat, Culture, Risques) et **un module Sol** à base de règles. Ne jamais réintroduire d'agent « Température » séparé : il est fusionné dans Météo-Climat (choix justifié dans le mémoire).
- **Aucun chiffre inventé** (précision, taux de détection, rendement…) : une valeur affichée comme résultat doit venir d'une mesure réelle ou être clairement marquée comme exemple ou démonstration.
- Les conseils agronomiques (`fiches.json`, assistant) sont du conseil général ISRA / ANCAR ; toute nouvelle dose ou variété doit rester prudente et vérifiable.
- Les routes qui modifient des données sont protégées (`PROTEGEE` dans `main.py`, mot de passe `ADMIN_PASSWORD`). Une nouvelle route publique appelée par le site vitrine doit aussi être ajoutée à la liste `AUTORISEES` du relais Next.js.
- Toute nouvelle route de l'API a un test dans `backend/tests/test_api.py` (dans la classe `ApiTest`).
- `frontend/public/agrismart.html` est un fichier unique et autonome : garder HTML, CSS et JS dedans, sans étape de build.

## Déploiement

Chaque `git push` sur `main` déploie la production sur Vercel (projet `projet-m-moire-2`, https://projet-m-moire-2.vercel.app). Variables : `DATABASE_URL` (obligatoire en ligne), `ADMIN_PASSWORD`, `CORS_ORIGINS`. Vérifier ensuite `/`, `/tableau-de-bord` et `/api/health`.
