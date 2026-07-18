"""Service for user operations."""
from typing import List, Optional
from uuid import UUID
from sqlalchemy.orm import Session
from app import models, schemas


class UserService:
    """Service for managing users."""
    
    @staticmethod
    def create_user(db: Session, user_data: schemas.UserCreate) -> models.User:
        """Create a new user."""
        user = models.User(
            username=user_data.username,
            email=user_data.email
        )
        db.add(user)
        db.commit()
        db.refresh(user)
        return user
    
    @staticmethod
    def get_user(db: Session, user_id: UUID) -> Optional[models.User]:
        """Get a user by ID."""
        return db.query(models.User).filter(models.User.id == user_id).first()
    
    @staticmethod
    def get_user_by_username(db: Session, username: str) -> Optional[models.User]:
        """Get a user by username."""
        return db.query(models.User).filter(models.User.username == username).first()
    
    @staticmethod
    def get_user_by_email(db: Session, email: str) -> Optional[models.User]:
        """Get a user by email."""
        return db.query(models.User).filter(models.User.email == email).first()
    
    @staticmethod
    def get_users(db: Session, limit: int = 50, offset: int = 0) -> List[models.User]:
        """Get list of all users."""
        return db.query(models.User).offset(offset).limit(limit).all()



