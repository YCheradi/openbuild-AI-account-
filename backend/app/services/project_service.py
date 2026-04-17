from sqlalchemy.orm import Session
from fastapi import HTTPException, status
from typing import List, Optional
from app.models.project import Project, ProjectStatus
from app.models.user import User
from app.schemas.project import ProjectCreate, ProjectUpdate


class ProjectService:
    
    @staticmethod
    def get_project_by_id(db: Session, project_id: int, user_id: int) -> Optional[Project]:
        """Get project by ID ensuring it belongs to the user"""
        return db.query(Project).filter(
            Project.id == project_id,
            Project.user_id == user_id
        ).first()
    
    @staticmethod
    def get_user_projects(db: Session, user_id: int) -> List[Project]:
        """Get all projects for a user"""
        return db.query(Project).filter(
            Project.user_id == user_id
        ).order_by(Project.created_at.desc()).all()
    
    @staticmethod
    def create_project(db: Session, project_data: ProjectCreate, user_id: int) -> Project:
        """Create a new project for a user"""
        db_project = Project(
            user_id=user_id,
            name=project_data.name,
            description=project_data.description,
            surface=project_data.surface,
            floors=project_data.floors,
            rooms=project_data.rooms,
            constraints=project_data.constraints,
            status=ProjectStatus.DRAFT
        )
        
        db.add(db_project)
        db.commit()
        db.refresh(db_project)
        
        return db_project
    
    @staticmethod
    def update_project(
        db: Session,
        project_id: int,
        user_id: int,
        project_data: ProjectUpdate
    ) -> Project:
        """Update an existing project"""
        project = ProjectService.get_project_by_id(db, project_id, user_id)
        
        if not project:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Project not found"
            )
        
        # Update only provided fields
        update_data = project_data.model_dump(exclude_unset=True)
        for field, value in update_data.items():
            setattr(project, field, value)
        
        db.commit()
        db.refresh(project)
        
        return project
    
    @staticmethod
    def delete_project(db: Session, project_id: int, user_id: int) -> None:
        """Delete a project"""
        project = ProjectService.get_project_by_id(db, project_id, user_id)
        
        if not project:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Project not found"
            )
        
        db.delete(project)
        db.commit()
