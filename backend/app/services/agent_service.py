"""Service for agent operations."""
from typing import List, Optional, Dict, Any
from uuid import UUID
import secrets
from sqlalchemy.orm import Session
from app import models, schemas


class AgentService:
    """Service for managing agents."""
    
    @staticmethod
    def create_agent(db: Session, agent_data: schemas.AgentCreate) -> models.Agent:
        """Create a new agent."""
        # Generate API key for agent
        api_key = f"agent_{secrets.token_urlsafe(32)}"
        
        agent = models.Agent(
            name=agent_data.name,
            model=agent_data.model,
            system_prompt=agent_data.system_prompt,
            api_key=api_key,
            config=agent_data.config
        )
        db.add(agent)
        db.commit()
        db.refresh(agent)
        return agent
    
    @staticmethod
    def get_agent(db: Session, agent_id: UUID) -> Optional[models.Agent]:
        """Get an agent by ID."""
        return db.query(models.Agent).filter(models.Agent.id == agent_id).first()
    
    @staticmethod
    def get_agent_by_api_key(db: Session, api_key: str) -> Optional[models.Agent]:
        """Get an agent by API key."""
        return db.query(models.Agent).filter(models.Agent.api_key == api_key).first()
    
    @staticmethod
    def get_agents(db: Session, limit: int = 50, offset: int = 0) -> List[models.Agent]:
        """Get list of all agents."""
        return db.query(models.Agent).offset(offset).limit(limit).all()
    
    @staticmethod
    def update_agent(
        db: Session,
        agent_id: UUID,
        update_data: Dict
    ) -> Optional[models.Agent]:
        """Update an agent."""
        agent = AgentService.get_agent(db, agent_id)
        if not agent:
            return None
        
        for key, value in update_data.items():
            if hasattr(agent, key):
                setattr(agent, key, value)
        
        db.commit()
        db.refresh(agent)
        return agent
    
    @staticmethod
    def delete_agent(db: Session, agent_id: UUID) -> bool:
        """Delete an agent."""
        agent = AgentService.get_agent(db, agent_id)
        if not agent:
            return False
        
        db.delete(agent)
        db.commit()
        return True

