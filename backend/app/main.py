from datetime import datetime, timezone

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.database import Base, engine
from app.routers import admin, analyze, auth, chat, emergency, history, predict, profile, reports

app = FastAPI(title="MediAI Nexus API", version="1.0.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.on_event("startup")
def on_startup() -> None:
    Base.metadata.create_all(bind=engine)


@app.get("/health")
def health() -> dict:
    return {"status": "ok", "time": datetime.now(timezone.utc).isoformat()}


@app.get("/health-tips")
def health_tips() -> dict:
    return {
        "tips": [
            "Prioritize consistent sleep and daylight exposure.",
            "Hydrate regularly; adjust for heat and exercise.",
            "Keep vaccinations and preventive screenings up to date.",
            "Build movement into your day, even in short bursts.",
            "If symptoms are new, severe, or worsening, contact a clinician.",
        ],
        "disclaimer": (
            "This chatbot provides preliminary guidance and is not a replacement for professional medical consultation."
        ),
    }


app.include_router(auth.router)
app.include_router(chat.router)
app.include_router(predict.router)
app.include_router(analyze.router)
app.include_router(emergency.router)
app.include_router(history.router)
app.include_router(admin.router)
app.include_router(reports.router)
app.include_router(profile.router)
