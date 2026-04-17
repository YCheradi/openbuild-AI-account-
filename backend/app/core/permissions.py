from typing import Iterable

from fastapi import Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.models.subscription import Subscription, SubscriptionPlan, SubscriptionStatus
from app.models.user import User, UserRole
from app.routes.auth import get_current_user
from app.schemas.user import UserResponse


def require_admin(
    current_user: UserResponse = Depends(get_current_user),
    db: Session = Depends(get_db)
) -> UserResponse:
    user = db.query(User).filter(User.id == current_user.id).first()
    if not user or user.role != UserRole.ADMIN:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Admin access required"
        )
    return current_user


def require_active_subscription(
    current_user: UserResponse = Depends(get_current_user),
    db: Session = Depends(get_db)
) -> Subscription:
    subscription = db.query(Subscription).filter(Subscription.user_id == current_user.id).first()
    if not subscription:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="No subscription found"
        )
    if subscription.status != SubscriptionStatus.ACTIVE:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Inactive subscription"
        )
    return subscription


def require_plan_access(allowed_plans: Iterable[SubscriptionPlan]):
    allowed = set(allowed_plans)

    def dependency(
        subscription: Subscription = Depends(require_active_subscription)
    ) -> Subscription:
        if subscription.plan_name not in allowed:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Your subscription plan does not allow this feature"
            )
        return subscription

    return dependency
