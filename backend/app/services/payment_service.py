from uuid import uuid4

from fastapi import HTTPException, status
from sqlalchemy.orm import Session

from app.models.subscription import SubscriptionPlan, SubscriptionStatus
from app.models.user import User
from app.schemas.payment import PaymentResponse, PaymentStatus
from app.schemas.subscription import SubscriptionUpdate
from app.services.subscription_service import SubscriptionService


class PaymentService:
    PLAN_PRICES = {
        SubscriptionPlan.BASIC: 19.0,
        SubscriptionPlan.PRO: 49.0,
        SubscriptionPlan.ENTERPRISE: 99.0,
    }
    DEFAULT_CURRENCY = "EUR"
    MOCK_PAYMENT_PREFIX = "mock_pay"

    @staticmethod
    def calculate_plan_price(plan_name: SubscriptionPlan) -> float:
        amount = PaymentService.PLAN_PRICES.get(plan_name)
        if amount is None:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Subscription plan pricing not found",
            )
        return amount

    @staticmethod
    def create_mock_checkout(user: User, plan_name: SubscriptionPlan) -> PaymentResponse:
        if not user:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="User not found",
            )

        amount = PaymentService.calculate_plan_price(plan_name)
        payment_reference = f"{PaymentService.MOCK_PAYMENT_PREFIX}_{user.id}_{uuid4().hex[:16]}"

        return PaymentResponse(
            plan_name=plan_name,
            amount=amount,
            currency=PaymentService.DEFAULT_CURRENCY,
            payment_status=PaymentStatus.PENDING,
            payment_reference=payment_reference,
        )

    @staticmethod
    def confirm_mock_payment(
        db: Session,
        user: User,
        plan_name: SubscriptionPlan,
        payment_reference: str,
    ) -> PaymentResponse:
        if not user:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="User not found",
            )

        if not payment_reference.startswith(PaymentService.MOCK_PAYMENT_PREFIX):
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Invalid payment reference",
            )

        SubscriptionService.create_or_update_subscription(
            db,
            user,
            SubscriptionUpdate(
                plan_name=plan_name,
                status=SubscriptionStatus.ACTIVE,
            ),
        )

        return PaymentResponse(
            plan_name=plan_name,
            amount=PaymentService.calculate_plan_price(plan_name),
            currency=PaymentService.DEFAULT_CURRENCY,
            payment_status=PaymentStatus.SUCCEEDED,
            payment_reference=payment_reference,
        )

    @staticmethod
    def get_pricing() -> dict[str, float]:
        return {
            plan.value: price
            for plan, price in PaymentService.PLAN_PRICES.items()
        }
