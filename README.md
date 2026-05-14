# MediAI Nexus – Intelligent Healthcare Assistant

Full-stack MVP: **Next.js 14** frontend, **FastAPI** backend, **PostgreSQL** (or **SQLite** for local dev), **JWT** auth, **Fernet-style encryption** for chat payloads, **Random Forest + XGBoost + Logistic Regression** ensemble, **OpenAI** optional streaming, **Docker Compose**, and deployment notes for **Vercel** + **Railway/Render**.

> **Medical safety:** This software never issues a definitive diagnosis, never prescribes medications, and always surfaces the disclaimer: *“This chatbot provides preliminary guidance and is not a replacement for professional medical consultation.”*

## Repository layout

```
surender/
├── frontend/          # Next.js (App Router, Tailwind, Framer Motion, next-themes)
├── backend/           # FastAPI service (`app/`)
├── ml/                # Training script, saved models, evaluation artifacts
├── datasets/          # Generated CSV when you run training
├── docker-compose.yml
└── README.md
```

## Quick start (development)

### 1. Train ML models (once)

```bash
cd surender
pip install -r ml/requirements.txt
python ml/train_models.py
```

This writes `ml/models/*.joblib`, `metadata.json`, `label_encoder.joblib`, and plots under `ml/artifacts/`.

### 2. Backend API

```bash
cd backend
python -m venv .venv
.venv\Scripts\activate   # Windows
pip install -r requirements.txt
copy ..\.env.example .env   # or set env vars manually
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

Default `DATABASE_URL` is SQLite (`sqlite:///./mediai.db` inside `backend/`). For Postgres set:

`DATABASE_URL=postgresql+psycopg://USER:PASS@HOST:5432/DBNAME`

**Admin bootstrap:** set `ADMIN_BOOTSTRAP_EMAIL` to the first email you register with to receive `is_admin=true` (for `/admin/stats`).

### 3. Frontend

```bash
cd frontend
npm install
set NEXT_PUBLIC_API_URL=http://127.0.0.1:8000   # Windows cmd
npm run dev
```

Open `http://localhost:3000`.

## API surface (selected)

| Method | Path | Notes |
|--------|------|--------|
| POST | `/register`, `/login` | JWT bearer |
| POST | `/forgot-password`, `/reset-password` | Dev token returned for testing |
| GET | `/profile` | Auth |
| PATCH | `/profile` | Auth |
| POST | `/chat` | `stream: true` uses OpenAI if `OPENAI_API_KEY` set |
| POST | `/predict` | Symptom vector → ensemble output |
| POST | `/analyze-symptoms` | NLP-style extraction + follow-ups |
| POST | `/emergency-check` | Optional `Authorization` logs alert for user |
| GET | `/history` | Decrypted chat sessions |
| GET | `/predictions/history` | Stored predictions |
| GET | `/admin/stats` | Admin only |
| GET | `/report/pdf` | Non-clinical PDF summary |
| GET | `/health`, `/health-tips` | Public |

## Docker

```bash
docker compose up --build
```

API on `:8000`, Postgres on `:5432`. Copy trained `ml/models` into the image context (already in `backend/Dockerfile`).

## Deployment

- **Frontend (Vercel):** import the `frontend` directory; set `NEXT_PUBLIC_API_URL` to your public API URL; enable Node 20.x.
- **Backend (Railway / Render):** deploy `backend` with start command `uvicorn app.main:app --host 0.0.0.0 --port $PORT`; set `DATABASE_URL`, `SECRET_KEY`, `OPENAI_API_KEY`, `FERNET_KEY` (optional dedicated key), `ADMIN_BOOTSTRAP_EMAIL`.
- **Models:** run `python ml/train_models.py` in CI or locally and sync `ml/models` to object storage or bake into the image.

## HIPAA-style notes

This is a **hackathon / MVP** reference: it uses encryption-at-rest for message fields and JWT for transport auth. **HIPAA compliance** requires BAAs, audit logging, access controls, retention policies, and infrastructure hardening — not provided here.

## TensorFlow / PyTorch

The inference path is **scikit-learn + XGBoost** for portability. You can export embeddings or logits from a deep model and fuse them in `ml/train_models.py` (see comments in that file for extension points).

## License

Educational use. Not a medical device. Use at your own risk.
