from pydantic import BaseModel, Field
from datetime import datetime
from typing import Optional, Dict, Any
from app.models.plan import PlanStatus


class PlanBase(BaseModel):
    name: str = Field(..., min_length=1, max_length=200)


class PlanCreate(PlanBase):
    project_id: int
    generation_params: Dict[str, Any] = Field(default_factory=dict)


class PlanResponse(PlanBase):
    id: int
    project_id: int
    status: PlanStatus
    score: Optional[float] = None
    is_selected: bool
    layout_data: Dict[str, Any]
    file_2d_path: Optional[str] = None
    file_3d_path: Optional[str] = None
    created_at: datetime
    updated_at: Optional[datetime] = None
    
    class Config:
        from_attributes = True
