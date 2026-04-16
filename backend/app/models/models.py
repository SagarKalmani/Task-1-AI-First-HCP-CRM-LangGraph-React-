"""SQLAlchemy models for HCP CRM database."""

from datetime import datetime, date, time
from sqlalchemy import (
    Column, Integer, String, Text, Date, Time,
    DateTime, ForeignKey, Enum
)
from sqlalchemy.orm import relationship
from app.database import Base
import enum


class SentimentEnum(str, enum.Enum):
    POSITIVE = "Positive"
    NEUTRAL = "Neutral"
    NEGATIVE = "Negative"


class InteractionTypeEnum(str, enum.Enum):
    MEETING = "Meeting"
    CALL = "Call"
    EMAIL = "Email"
    VIDEO_CALL = "Video Call"
    CONFERENCE = "Conference"


class HCP(Base):
    """Healthcare Professional model."""
    __tablename__ = "hcps"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(255), nullable=False, index=True)
    specialty = Column(String(255), nullable=True)
    institution = Column(String(255), nullable=True)
    email = Column(String(255), nullable=True)
    phone = Column(String(50), nullable=True)
    territory = Column(String(255), nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)

    # Relationships
    interactions = relationship("Interaction", back_populates="hcp", cascade="all, delete-orphan")

    def __repr__(self):
        return f"<HCP(id={self.id}, name='{self.name}')>"


class Interaction(Base):
    """HCP Interaction log model."""
    __tablename__ = "interactions"

    id = Column(Integer, primary_key=True, index=True)
    hcp_id = Column(Integer, ForeignKey("hcps.id"), nullable=False, index=True)
    interaction_type = Column(String(50), default="Meeting")
    interaction_date = Column(Date, nullable=False)
    interaction_time = Column(Time, nullable=True)
    topics_discussed = Column(Text, nullable=True)
    summary = Column(Text, nullable=True)
    sentiment = Column(String(20), default="Neutral")
    outcomes = Column(Text, nullable=True)
    follow_up_actions = Column(Text, nullable=True)
    ai_suggestions = Column(Text, nullable=True)
    created_via = Column(String(20), default="form")  # 'form' or 'chat'
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    # Relationships
    hcp = relationship("HCP", back_populates="interactions")
    attendees = relationship("InteractionAttendee", back_populates="interaction", cascade="all, delete-orphan")
    materials = relationship("InteractionMaterial", back_populates="interaction", cascade="all, delete-orphan")
    samples = relationship("InteractionSample", back_populates="interaction", cascade="all, delete-orphan")
    follow_ups = relationship("FollowUp", back_populates="interaction", cascade="all, delete-orphan")

    def __repr__(self):
        return f"<Interaction(id={self.id}, hcp_id={self.hcp_id}, type='{self.interaction_type}')>"


class InteractionAttendee(Base):
    """Attendees for an interaction."""
    __tablename__ = "interaction_attendees"

    id = Column(Integer, primary_key=True, index=True)
    interaction_id = Column(Integer, ForeignKey("interactions.id"), nullable=False)
    attendee_name = Column(String(255), nullable=False)

    interaction = relationship("Interaction", back_populates="attendees")


class Material(Base):
    """Marketing/educational materials."""
    __tablename__ = "materials"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(255), nullable=False)
    type = Column(String(100), nullable=True)
    description = Column(Text, nullable=True)

    interaction_materials = relationship("InteractionMaterial", back_populates="material")


class InteractionMaterial(Base):
    """Junction table for interactions and materials."""
    __tablename__ = "interaction_materials"

    id = Column(Integer, primary_key=True, index=True)
    interaction_id = Column(Integer, ForeignKey("interactions.id"), nullable=False)
    material_id = Column(Integer, ForeignKey("materials.id"), nullable=False)

    interaction = relationship("Interaction", back_populates="materials")
    material = relationship("Material", back_populates="interaction_materials")


class Sample(Base):
    """Drug samples."""
    __tablename__ = "samples"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(255), nullable=False)
    product = Column(String(255), nullable=True)
    description = Column(Text, nullable=True)

    interaction_samples = relationship("InteractionSample", back_populates="sample")


class InteractionSample(Base):
    """Junction table for interactions and samples."""
    __tablename__ = "interaction_samples"

    id = Column(Integer, primary_key=True, index=True)
    interaction_id = Column(Integer, ForeignKey("interactions.id"), nullable=False)
    sample_id = Column(Integer, ForeignKey("samples.id"), nullable=False)
    quantity = Column(Integer, default=1)

    interaction = relationship("Interaction", back_populates="samples")
    sample = relationship("Sample", back_populates="interaction_samples")


class FollowUp(Base):
    """Follow-up actions from interactions."""
    __tablename__ = "follow_ups"

    id = Column(Integer, primary_key=True, index=True)
    interaction_id = Column(Integer, ForeignKey("interactions.id"), nullable=False)
    action = Column(Text, nullable=False)
    due_date = Column(Date, nullable=True)
    status = Column(String(50), default="Pending")
    created_at = Column(DateTime, default=datetime.utcnow)

    interaction = relationship("Interaction", back_populates="follow_ups")
