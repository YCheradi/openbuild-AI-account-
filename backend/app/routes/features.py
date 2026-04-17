from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.permissions import require_active_subscription
from app.models.subscription import SubscriptionPlan
from app.routes.auth import get_current_user
from app.schemas.user import UserResponse
from app.services.auth_service import AuthService
from app.services.subscription_service import SubscriptionService

router = APIRouter(prefix="/features", tags=["features"])


@router.post("/generate-plan")
def generate_plan_access(
    current_user: UserResponse = Depends(get_current_user),
    subscription=Depends(require_active_subscription),
    db: Session = Depends(get_db),
):
    user = AuthService.get_user_by_id(db, current_user.id)

    if subscription.plan_name == SubscriptionPlan.BASIC:
        subscription = SubscriptionService.increment_generation_usage(db, user)

    return {
        "message": "Plan generation allowed",
        "plan": subscription.plan_name.value,
    }
