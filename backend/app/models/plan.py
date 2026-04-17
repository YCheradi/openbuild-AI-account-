from sqlalchemy import Column, Integer, String, Float, DateTime, ForeignKey, Text, Enum, JSON, Boolean
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from app.core.database import Base
import enum


class PlanStatus(str, enum.Enum):
    PENDING = "pending"
    GENERATING = "generating"
    READY = "ready"
    OPTIMIZED = "optimized"
    ERROR = "error"


class Plan(Base):
    __tablename__ = "plans"
    
    id = Column(Integer, primary_key=True, index=True)
    project_id = Column(Integer, ForeignKey("projects.id", ondelete="CASCADE"), nullable=False, index=True)
    
    name = Column(String(200), nullable=False)
    status = Column(Enum(PlanStatus), default=PlanStatus.PENDING, nullable=False)
    
    # Plan data (JSON structure for 2D/3D data)
    layout_data = Column(JSON, default=dict)
    score = Column(Float)  # Evaluation score
    
    # Metadata
    is_selected = Column(Boolean, default=False)  # User selected this plan
    generation_params = Column(JSON, default=dict)
    
    # File paths (for exports)
    file_2d_path = Column(String(500))
    file_3d_path = Column(String(500))
    
    created_at = Column(DateTime(timezone=True), server_default=func.now(), nullable=False)
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())
    
    # Relationships
    project = relationship("Project", back_populates="plans")
    
    def __repr__(self):
        return f"<Plan(id={self.id}, project_id={self.project_id}, status={self.status})>"
