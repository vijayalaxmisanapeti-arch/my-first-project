import json
from datetime import datetime
from sqlalchemy import Column, Integer, String, Float, DateTime, ForeignKey, Text, Boolean
from sqlalchemy.orm import relationship
from database import Base

class Gesture(Base):
    __tablename__ = "gestures"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(100), unique=True, nullable=False, index=True)
    message = Column(String(500), nullable=False)
    sample_count = Column(Integer, default=0)
    # Captured thumbnail/image of the user's hand (base64 data URL)
    image_data = Column(Text, nullable=True)
    # Prototype is a JSON string containing normalized mean feature vector and variance
    prototype_data = Column(Text, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    samples = relationship("GestureSample", back_populates="gesture", cascade="all, delete-orphan")

    def get_prototype(self):
        if self.prototype_data:
            try:
                return json.loads(self.prototype_data)
            except Exception:
                return None
        return None

    def set_prototype(self, data):
        self.prototype_data = json.dumps(data) if data is not None else None


class GestureSample(Base):
    __tablename__ = "gesture_samples"

    id = Column(Integer, primary_key=True, index=True)
    gesture_id = Column(Integer, ForeignKey("gestures.id"), nullable=False)
    # Features stored as JSON list of floats
    features = Column(Text, nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow)

    gesture = relationship("Gesture", back_populates="samples")

    def get_features(self):
        try:
            return json.loads(self.features)
        except Exception:
            return []


class ActivityLog(Base):
    __tablename__ = "activity_logs"

    id = Column(Integer, primary_key=True, index=True)
    gesture_id = Column(Integer, ForeignKey("gestures.id", ondelete="SET NULL"), nullable=True)
    gesture_name = Column(String(100), nullable=False)
    message = Column(String(500), nullable=False)
    confidence = Column(Float, nullable=False)
    status = Column(String(50), default="RECOGNIZED") # RECOGNIZED, UNCERTAIN, UNKNOWN
    timestamp = Column(DateTime, default=datetime.utcnow, index=True)

    feedback = relationship("CaregiverFeedback", back_populates="activity", uselist=False, cascade="all, delete-orphan")


class CaregiverFeedback(Base):
    __tablename__ = "caregiver_feedback"

    id = Column(Integer, primary_key=True, index=True)
    activity_id = Column(Integer, ForeignKey("activity_logs.id", ondelete="CASCADE"), nullable=False, unique=True)
    feedback_type = Column(String(50), nullable=False) # CORRECT, INCORRECT, NEEDS_IMPROVEMENT
    comment = Column(Text, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)

    activity = relationship("ActivityLog", back_populates="feedback")


class SystemSetting(Base):
    __tablename__ = "system_settings"

    id = Column(Integer, primary_key=True, index=True)
    recognition_threshold = Column(Float, default=0.85) # 0.85 = 85%
    speech_rate = Column(Integer, default=150) # WPM
    speech_volume = Column(Float, default=1.0) # 0.0 to 1.0
    speech_pitch = Column(Float, default=1.0)
    camera_id = Column(String(100), default="default")
    demo_mode = Column(Boolean, default=False)
    reduced_motion = Column(Boolean, default=False)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
