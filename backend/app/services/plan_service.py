from sqlalchemy.orm import Session
from fastapi import HTTPException, status
from typing import List, Optional
from app.models.plan import Plan, PlanStatus
from app.models.project import Project
from app.schemas.plan import PlanCreate


class PlanService:
    
    @staticmethod
    def get_plan_by_id(db: Session, plan_id: int, user_id: int) -> Optional[Plan]:
        """Get plan by ID ensuring project belongs to user"""
        return db.query(Plan).join(Project).filter(
            Plan.id == plan_id,
            Project.user_id == user_id
        ).first()
    
    @staticmethod
    def get_project_plans(db: Session, project_id: int, user_id: int) -> List[Plan]:
        """Get all plans for a specific project"""
        return db.query(Plan).join(Project).filter(
            Plan.project_id == project_id,
            Project.user_id == user_id
        ).order_by(Plan.created_at.desc()).all()
    
    @staticmethod
    def create_plan(db: Session, plan_data: PlanCreate, user_id: int) -> Plan:
        """Create a new plan for a project"""
        # Verify project exists and belongs to user
        project = db.query(Project).filter(
            Project.id == plan_data.project_id,
            Project.user_id == user_id
        ).first()
        
        if not project:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Project not found"
            )
        
        db_plan = Plan(
            project_id=plan_data.project_id,
            name=plan_data.name,
            status=PlanStatus.PENDING,
            generation_params=plan_data.generation_params,
            layout_data={}
        )
        
        db.add(db_plan)
        db.commit()
        db.refresh(db_plan)
        
        return db_plan
    
    @staticmethod
    def select_plan(db: Session, plan_id: int, user_id: int) -> Plan:
        """Mark a plan as selected and unselect others"""
        plan = PlanService.get_plan_by_id(db, plan_id, user_id)
        
        if not plan:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Plan not found"
            )
        
        # Unselect all other plans for this project
        db.query(Plan).filter(
            Plan.project_id == plan.project_id,
            Plan.id != plan_id
        ).update({"is_selected": False})
        
        # Select this plan
        plan.is_selected = True
        
        db.commit()
        db.refresh(plan)
        
        return plan
    
    @staticmethod
    def delete_plan(db: Session, plan_id: int, user_id: int) -> None:
        """Delete a plan"""
        plan = PlanService.get_plan_by_id(db, plan_id, user_id)
        
        if not plan:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Plan not found"
            )
        
        db.delete(plan)
        db.commit()
