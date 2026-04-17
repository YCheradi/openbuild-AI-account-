from enum import Enum

from pydantic import BaseModel

from app.models.subscription import SubscriptionPlan


class PaymentStatus(str, Enum):
    PENDING = "pending"
    SUCCEEDED = "succeeded"
    FAILED = "failed"


class PaymentRequest(BaseModel):
    plan_name: SubscriptionPlan


class PaymentResponse(BaseModel):
    plan_name: SubscriptionPlan
    amount: float
    currency: str
    payment_status: PaymentStatus
    payment_reference: str


class SubscriptionActivationRequest(BaseModel):
    plan_name: SubscriptionPlan
    payment_reference: str
