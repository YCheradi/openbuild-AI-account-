from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List

from app.core.database import get_db
from app.routes.auth import get_current_user
from app.schemas.plan import PlanCreate, PlanResponse
from app.schemas.user import UserResponse
from app.services.plan_service import PlanService
from app.services.project_service import ProjectService

router = APIRouter(prefix="/plans", tags=["plans"])


@router.get("/project/{project_id}", response_model=List[PlanResponse])
def get_project_plans(
    project_id: int,
    current_user: UserResponse = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Get all plans for a specific project"""
    # Verify project exists and belongs to user
    project = ProjectService.get_project_by_id(db, project_id, current_user.id)
    if not project:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Project not found"
        )
    
    return PlanService.get_project_plans(db, project_id, current_user.id)


@router.post("", response_model=PlanResponse, status_code=status.HTTP_201_CREATED)
def create_plan(
    plan_data: PlanCreate,
    current_user: UserResponse = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Create a new plan for a project"""
    return PlanService.create_plan(db, plan_data, current_user.id)


@router.get("/{plan_id}", response_model=PlanResponse)
def get_plan(
    plan_id: int,
    current_user: UserResponse = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Get a specific plan by ID"""
    plan = PlanService.get_plan_by_id(db, plan_id, current_user.id)
    if not plan:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Plan not found"
        )
    return plan


@router.post("/{plan_id}/select", response_model=PlanResponse)
def select_plan(
    plan_id: int,
    current_user: UserResponse = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Mark a plan as selected"""
    return PlanService.select_plan(db, plan_id, current_user.id)


@router.delete("/{plan_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_plan(
    plan_id: int,
    current_user: UserResponse = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Delete a plan"""
    PlanService.delete_plan(db, plan_id, current_user.id)
    return None
