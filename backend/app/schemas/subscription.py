from pydantic import BaseModel
from datetime import datetime
from typing import Optional
from app.models.subscription import SubscriptionPlan, SubscriptionStatus


class SubscriptionCreate(BaseModel):
    user_id: int
    plan_name: SubscriptionPlan
    renewal_date: Optional[datetime] = None
    status: SubscriptionStatus = SubscriptionStatus.ACTIVE


class SubscriptionUpdate(BaseModel):
    plan_name: SubscriptionPlan
    renewal_date: Optional[datetime] = None
    status: Optional[SubscriptionStatus] = None
    used_generations_this_month: Optional[int] = None


class SubscriptionResponse(BaseModel):
    id: int
    user_id: int
    plan_name: SubscriptionPlan
    status: SubscriptionStatus
    monthly_generation_limit: int
    used_generations_this_month: int
    renewal_date: datetime
    created_at: datetime
    updated_at: Optional[datetime] = None
    
    class Config:
        from_attributes = True


class PlanFeatureResponse(BaseModel):
    plan_name: SubscriptionPlan
    monthly_generation_limit: Optional[int]
    limited_3d_export: bool
    unlimited_generation: bool
    advanced_optimization: bool
    high_quality_export: bool
    advanced_generation: bool
    energy_optimization: bool
    team_collaboration: bool
    dedicated_api_access: bool