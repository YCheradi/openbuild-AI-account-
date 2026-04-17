from datetime import datetime, timedelta
from typing import Any, Dict

from fastapi import HTTPException, status
from sqlalchemy.orm import Session

from app.models.subscription import Subscription, SubscriptionPlan, SubscriptionStatus
from app.models.user import User
from app.schemas.subscription import SubscriptionCreate, SubscriptionUpdate


class SubscriptionService:
    PLAN_FEATURES: Dict[SubscriptionPlan, Dict[str, Any]] = {
        SubscriptionPlan.BASIC: {
            "plan_name": SubscriptionPlan.BASIC,
            "monthly_generation_limit": 10,
            "limited_3d_export": True,
            "unlimited_generation": False,
            "advanced_optimization": False,
            "high_quality_export": False,
            "advanced_generation": False,
            "energy_optimization": False,
            "team_collaboration": False,
            "dedicated_api_access": False,
        },
        SubscriptionPlan.PRO: {
            "plan_name": SubscriptionPlan.PRO,
            "monthly_generation_limit": None,
            "limited_3d_export": False,
            "unlimited_generation": True,
            "advanced_optimization": True,
            "high_quality_export": True,
            "advanced_generation": False,
            "energy_optimization": False,
            "team_collaboration": False,
            "dedicated_api_access": False,
        },
        SubscriptionPlan.ENTERPRISE: {
            "plan_name": SubscriptionPlan.ENTERPRISE,
            "monthly_generation_limit": None,
            "limited_3d_export": False,
            "unlimited_generation": True,
            "advanced_optimization": True,
            "high_quality_export": True,
            "advanced_generation": True,
            "energy_optimization": True,
            "team_collaboration": True,
            "dedicated_api_access": True,
        },
    }

    @staticmethod
    def get_plan_features(plan_name: SubscriptionPlan) -> Dict[str, Any]:
        features = SubscriptionService.PLAN_FEATURES.get(plan_name)
        if not features:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Subscription plan not found"
            )
        return features

    @staticmethod
    def renew_subscription_if_needed(db: Session, subscription: Subscription) -> Subscription:
        now = datetime.utcnow()
        renewal_date = subscription.renewal_date.replace(tzinfo=None) if subscription.renewal_date.tzinfo else subscription.renewal_date
        if renewal_date <= now:
            subscription.used_generations_this_month = 0
            subscription.renewal_date = now + timedelta(days=30)
            subscription.status = SubscriptionStatus.ACTIVE
            db.add(subscription)
            db.commit()
            db.refresh(subscription)
        return subscription

    @staticmethod
    def reset_monthly_usage_if_needed(db: Session, subscription: Subscription) -> Subscription:
        return SubscriptionService.renew_subscription_if_needed(db, subscription)

    @staticmethod
    def get_current_subscription(db: Session, user: User) -> Subscription:
        subscription = db.query(Subscription).filter(Subscription.user_id == user.id).first()
        if not subscription:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Subscription not found"
            )
        return SubscriptionService.renew_subscription_if_needed(db, subscription)

    @staticmethod
    def create_or_update_subscription(db: Session, user: User, plan_data: SubscriptionCreate | SubscriptionUpdate) -> Subscription:
        if not user:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="User not found"
            )

        plan_name = plan_data.plan_name
        features = SubscriptionService.get_plan_features(plan_name)
        monthly_limit = features["monthly_generation_limit"] or 1000000
        renewal_date = plan_data.renewal_date or (datetime.utcnow() + timedelta(days=30))
        status_value = getattr(plan_data, "status", SubscriptionStatus.ACTIVE) or SubscriptionStatus.ACTIVE

        subscription = db.query(Subscription).filter(Subscription.user_id == user.id).first()
        if subscription:
            subscription.plan_name = plan_name
            subscription.status = status_value
            subscription.monthly_generation_limit = monthly_limit
            if isinstance(plan_data, SubscriptionUpdate) and plan_data.used_generations_this_month is not None:
                subscription.used_generations_this_month = plan_data.used_generations_this_month
            renewal_override = getattr(plan_data, "renewal_date", None)
            if renewal_override is not None:
                subscription.renewal_date = renewal_override
            db.add(subscription)
        else:
            subscription = Subscription(
                user_id=user.id,
                plan_name=plan_name,
                status=status_value,
                monthly_generation_limit=monthly_limit,
                used_generations_this_month=getattr(plan_data, "used_generations_this_month", 0) or 0,
                renewal_date=renewal_date,
            )
            db.add(subscription)

        db.commit()
        db.refresh(subscription)
        return subscription

    @staticmethod
    def increment_generation_usage(db: Session, user: User) -> Subscription:
        subscription = SubscriptionService.get_current_subscription(db, user)
        subscription = SubscriptionService.renew_subscription_if_needed(db, subscription)
        if subscription.status != SubscriptionStatus.ACTIVE:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Subscription is not active"
            )
        if subscription.plan_name == SubscriptionPlan.BASIC and subscription.has_reached_limit():
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Monthly generation limit reached for Basic plan"
            )
        subscription.used_generations_this_month += 1
        db.add(subscription)
        db.commit()
        db.refresh(subscription)
        return subscription
