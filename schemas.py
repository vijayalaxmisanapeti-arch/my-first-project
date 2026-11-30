from pydantic import BaseModel, Field
from typing import List, Optional, Dict, Any
from datetime import datetime

class LandmarkPoint(BaseModel):
    x: float
    y: float
    z: float = 0.0

class LandmarkFrame(BaseModel):
    landmarks: List[LandmarkPoint]

class GestureBase(BaseModel):
    name: str = Field(..., min_length=1, max_length=100)
    message: str = Field(..., min_length=1, max_length=500)
    image_data: Optional[str] = None

class GestureCreate(GestureBase):
    samples: Optional[List[List[LandmarkPoint]]] = None

class GestureUpdate(BaseModel):
    name: Optional[str] = Field(None, min_length=1, max_length=100)
    message: Optional[str] = Field(None, min_length=1, max_length=500)
    image_data: Optional[str] = None

class GestureResponse(GestureBase):
    id: int
    sample_count: int
    has_prototype: bool
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True

class SampleBatch(BaseModel):
    # A list of frames, where each frame is a list of 21 landmark points
    samples: List[List[LandmarkPoint]]
    image_data: Optional[str] = None

class RecognitionRequest(BaseModel):
    landmarks: List[LandmarkPoint]
    threshold_override: Optional[float] = None

class RecognitionCandidate(BaseModel):
    gesture_id: int
    gesture_name: str
    message: str
    confidence: float
    similarity: float

class RecognitionResponse(BaseModel):
    matched: bool
    gesture_id: Optional[int] = None
    gesture_name: Optional[str] = None
    message: Optional[str] = None
    confidence: float # 0.0 to 1.0 (e.g. 0.947 for 94.7%)
    status: str # RECOGNIZED, UNCERTAIN, UNKNOWN
    threshold: float
    top_candidates: List[RecognitionCandidate] = []
    audio_base64: Optional[str] = None

class SpeechRequest(BaseModel):
    text: str
    rate: Optional[int] = None
    volume: Optional[float] = None

class SpeechResponse(BaseModel):
    success: bool
    text: str
    audio_base64: Optional[str] = None
    error: Optional[str] = None

class CaregiverFeedbackCreate(BaseModel):
    activity_id: int
    feedback_type: str = Field(..., description="CORRECT, INCORRECT, NEEDS_IMPROVEMENT")
    comment: Optional[str] = None

class CaregiverFeedbackResponse(BaseModel):
    id: int
    activity_id: int
    feedback_type: str
    comment: Optional[str] = None
    created_at: datetime

    class Config:
        from_attributes = True

class ActivityLogResponse(BaseModel):
    id: int
    gesture_id: Optional[int] = None
    gesture_name: str
    message: str
    confidence: float
    status: str
    timestamp: datetime
    feedback: Optional[CaregiverFeedbackResponse] = None

    class Config:
        from_attributes = True

class SystemSettingsSchema(BaseModel):
    recognition_threshold: float = 0.85
    speech_rate: int = 150
    speech_volume: float = 1.0
    speech_pitch: float = 1.0
    camera_id: str = "default"
    demo_mode: bool = False
    reduced_motion: bool = False

    class Config:
        from_attributes = True

class SystemStatusResponse(BaseModel):
    camera_ready: bool
    mediapipe_active: bool
    recognition_engine_ready: bool
    database_connected: bool
    speech_engine_ready: bool
    network_required: bool = False
    registered_gestures_count: int
    total_samples_recorded: int
    total_activity_events: int
