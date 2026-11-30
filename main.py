import os
from contextlib import asynccontextmanager
from fastapi import FastAPI, Depends, Query
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.orm import Session

from database import engine, Base, get_db
from models import SystemSetting
from seed_data import seed_default_gestures
from schemas import RecognitionRequest, RecognitionResponse

# Routers
from routes.gestures import router as gestures_router
from routes.recognition import router as recognition_router
from routes.activity import router as activity_router
from routes.caregiver import router as caregiver_router
from routes.speech import router as speech_router
from routes.system import router as system_router
from services.recognition import recognize_gesture
from services.speech import synthesize_speech_offline
from models import ActivityLog

# Create tables on import
Base.metadata.create_all(bind=engine)

@asynccontextmanager
async def lifespan(app: FastAPI):
    # Startup: ensure SQLite database tables & seeds
    Base.metadata.create_all(bind=engine)
    
    # Initialize settings and default canonical gestures
    from database import SessionLocal
    db = SessionLocal()
    try:
        settings = db.query(SystemSetting).first()
        if not settings:
            settings = SystemSetting(
                recognition_threshold=0.85,
                speech_rate=150,
                speech_volume=1.0,
                speech_pitch=1.0,
                demo_mode=False,
                reduced_motion=False
            )
            db.add(settings)
            db.commit()

        # Seed default gestures for immediate testing
        seed_default_gestures(db)
    finally:
        db.close()

    yield
    # Shutdown tasks if any

app = FastAPI(
    title="SILENT SIGNAL API",
    description="Offline-First AI Hand Gesture Recognition & Speech System Backend",
    version="1.0.0",
    lifespan=lifespan
)

# Enable CORS for frontend Vite dev server (http://localhost:5173, etc.)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Mount all feature routes
app.include_router(gestures_router)
app.include_router(recognition_router)
app.include_router(activity_router)
app.include_router(caregiver_router)
app.include_router(speech_router)
app.include_router(system_router)

from fastapi.responses import FileResponse

@app.get("/api/download")
@app.get("/download")
def download_project_zip():
    zip_path = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "silent-signal.zip")
    if not os.path.exists(zip_path):
        # Fallback to scratch root
        zip_path = "/Users/sahanaskalholgmail.com/.gemini/antigravity/scratch/silent-signal.zip"
    if not os.path.exists(zip_path):
        return {"error": "Zip file not found"}
    return FileResponse(
        path=zip_path,
        filename="silent-signal.zip",
        media_type="application/zip"
    )

@app.get("/api/health")
def health_check():
    return {
        "status": "healthy",
        "app": "SILENT SIGNAL",
        "tagline": "Give Your Hands a Voice.",
        "version": "1.0.0",
        "privacy": "LOCAL_PROCESSING_ONLY"
    }

# Direct `/api/recognize` matching requirement spec
@app.post("/api/recognize", response_model=RecognitionResponse, tags=["Recognition"])
def direct_recognize(
    payload: RecognitionRequest,
    log_event: bool = Query(True),
    synthesize_audio: bool = Query(False),
    db: Session = Depends(get_db)
):
    """Direct recognition endpoint matching section 28 requirement."""
    res = recognize_gesture(
        db=db,
        raw_landmarks=payload.landmarks,
        threshold_override=payload.threshold_override
    )

    audio_base64 = None
    if res["matched"] and log_event:
        last_log = db.query(ActivityLog).order_by(ActivityLog.id.desc()).first()
        from datetime import datetime, timedelta
        should_log = True
        if last_log and last_log.gesture_name == res["gesture_name"]:
            if (datetime.utcnow() - last_log.timestamp) < timedelta(seconds=3):
                should_log = False

        if should_log:
            activity = ActivityLog(
                gesture_id=res["gesture_id"],
                gesture_name=res["gesture_name"],
                message=res["message"],
                confidence=res["confidence"],
                status=res["status"]
            )
            db.add(activity)
            db.commit()

        if synthesize_audio:
            speech_res = synthesize_speech_offline(res["message"])
            audio_base64 = speech_res.get("audio_base64")

    return RecognitionResponse(
        matched=res["matched"],
        gesture_id=res["gesture_id"],
        gesture_name=res["gesture_name"],
        message=res["message"],
        confidence=res["confidence"],
        status=res["status"],
        threshold=res["threshold"],
        top_candidates=res.get("top_candidates", []),
        audio_base64=audio_base64
    )

if __name__ == "__main__":
    import uvicorn
    uvicorn.run("main:app", host="127.0.0.1", port=8000, reload=True)
