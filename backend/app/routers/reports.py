import json
from io import BytesIO

from fastapi import APIRouter, Depends
from fastapi.responses import StreamingResponse
from reportlab.lib.pagesizes import letter
from reportlab.pdfgen import canvas
from sqlalchemy.orm import Session

from app.database import get_db
from app.deps import get_current_user
from app.models import PredictionRecord, User
from app.schemas import DISCLAIMER

router = APIRouter(tags=["reports"])


@router.get("/report/pdf")
def medical_summary_pdf(db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    buffer = BytesIO()
    c = canvas.Canvas(buffer, pagesize=letter)
    _, height = letter
    y = height - 72
    c.setFont("Helvetica-Bold", 14)
    c.drawString(72, y, "MediAI Nexus — Personal health summary (non-clinical)")
    y -= 28
    c.setFont("Helvetica", 10)
    c.drawString(72, y, f"Patient: {user.full_name} ({user.email})")
    y -= 18
    c.drawString(72, y, DISCLAIMER)
    y -= 28
    preds = (
        db.query(PredictionRecord)
        .filter(PredictionRecord.user_id == user.id)
        .order_by(PredictionRecord.created_at.desc())
        .limit(10)
        .all()
    )
    c.setFont("Helvetica-Bold", 12)
    c.drawString(72, y, "Recent model outputs (informational)")
    y -= 18
    c.setFont("Helvetica", 9)
    for pr in preds:
        if y < 100:
            c.showPage()
            y = height - 72
        try:
            data = json.loads(pr.results_json)
            top = data.get("consensus_top", [])[:3]
            line = pr.created_at.isoformat() + " — " + ", ".join(
                f"{t.get('disease')} ({t.get('confidence')})" for t in top
            )
        except Exception:
            line = pr.id
        for chunk in [line[i : i + 110] for i in range(0, len(line), 110)]:
            c.drawString(72, y, chunk)
            y -= 14
    c.save()
    buffer.seek(0)
    return StreamingResponse(
        buffer,
        media_type="application/pdf",
        headers={"Content-Disposition": 'attachment; filename="mediai-summary.pdf"'},
    )
