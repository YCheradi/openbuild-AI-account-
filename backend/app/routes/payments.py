from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.routes.auth import get_current_user
from app.schemas.payment import PaymentRequest, PaymentResponse, SubscriptionActivationRequest
from app.schemas.user import UserResponse
from app.services.auth_service import AuthService
from app.services.payment_service import PaymentService

router = APIRouter(prefix="/payments", tags=["payments"])


@router.post("/checkout", response_model=PaymentResponse)
def create_checkout(
    payment_request: PaymentRequest,
    current_user: UserResponse = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    user = AuthService.get_user_by_id(db, current_user.id)
    return PaymentService.create_mock_checkout(user, payment_request.plan_name)


@router.post("/confirm", response_model=PaymentResponse)
def confirm_payment(
    activation_request: SubscriptionActivationRequest,
    current_user: UserResponse = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    user = AuthService.get_user_by_id(db, current_user.id)
    return PaymentService.confirm_mock_payment(
        db,
        user,
        activation_request.plan_name,
        activation_request.payment_reference,
    )


@router.get("/pricing")
def get_pricing():
    return PaymentService.get_pricing()
