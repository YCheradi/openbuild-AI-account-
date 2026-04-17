from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.permissions import require_admin
from app.models.subscription import SubscriptionPlan
from app.models.user import User
from app.routes.auth import get_current_user
from app.schemas.subscription import (
    PlanFeatureResponse,
    SubscriptionCreate,
    SubscriptionResponse,
)
from app.schemas.user import UserResponse
from app.services.auth_service import AuthService
from app.services.subscription_service import SubscriptionService

router = APIRouter(prefix="/subscriptions", tags=["subscriptions"])


@router.get("/me", response_model=SubscriptionResponse)
def get_my_subscription(
    current_user: UserResponse = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    user = AuthService.get_user_by_id(db, current_user.id)
    return SubscriptionService.get_current_subscription(db, user)


@router.post("/assign-plan", response_model=SubscriptionResponse)
def assign_plan(
    plan_data: SubscriptionCreate,
    _: UserResponse = Depends(require_admin),
    db: Session = Depends(get_db)
):
    user = AuthService.get_user_by_id(db, plan_data.user_id)
    return SubscriptionService.create_or_update_subscription(db, user, plan_data)


@router.get("/features/{plan_name}", response_model=PlanFeatureResponse)
def get_plan_features(plan_name: SubscriptionPlan):
    return PlanFeatureResponse(**SubscriptionService.get_plan_features(plan_name))
