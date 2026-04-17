from pydantic import BaseModel, Field
from datetime import datetime
from typing import Optional, Dict, Any
from app.models.project import ProjectStatus


class ProjectBase(BaseModel):
    name: str = Field(..., min_length=1, max_length=200)
    description: Optional[str] = None
    surface: float = Field(..., gt=0)
    floors: int = Field(default=1, ge=1)
    rooms: int = Field(..., ge=1)
    constraints: Dict[str, Any] = Field(default_factory=dict)


class ProjectCreate(ProjectBase):
    pass


class ProjectUpdate(BaseModel):
    name: Optional[str] = Field(None, min_length=1, max_length=200)
    description: Optional[str] = None
    surface: Optional[float] = Field(None, gt=0)
    floors: Optional[int] = Field(None, ge=1)
    rooms: Optional[int] = Field(None, ge=1)
    constraints: Optional[Dict[str, Any]] = None


class ProjectResponse(ProjectBase):
    id: int
    user_id: int
    status: ProjectStatus
    created_at: datetime
    updated_at: Optional[datetime] = None
    
    class Config:
        from_attributes = True
