# Task Manager API

API Fullstack pour gestion de tâches (CRUD) avec :
- FastAPI (Python)
- SQLAlchemy + SQLite
- JWT auth
- WebSocket notifications
- Frontend léger (HTML/JS)

## Installation

```bash
cd task_manager
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt
```

## Lancement

```bash
uvicorn main:app --reload
```

## Tests

```bash
pytest
```

## Déploiement

À configurer selon la cible (Heroku, Railway, etc.).
