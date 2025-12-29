#!/usr/bin/env python3
"""Database migration script for toolset tables."""
import sys
import os

# Add parent directory to path
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from sqlalchemy import text
from app.database import engine, SessionLocal
from app.models import Base, ToolExecution, AgentMemory


def create_tables():
    """Create new toolset-related tables."""
    print("Creating toolset tables...")
    
    # Create tables
    Base.metadata.create_all(bind=engine, tables=[
        ToolExecution.__table__,
        AgentMemory.__table__
    ])
    
    print("✓ Tables created successfully!")


def verify_tables():
    """Verify tables were created."""
    print("\nVerifying tables...")
    
    db = SessionLocal()
    try:
        # Check tool_executions table
        result = db.execute(text(
            "SELECT table_name FROM information_schema.tables "
            "WHERE table_name IN ('tool_executions', 'agent_memories')"
        ))
        tables = [row[0] for row in result]
        
        if 'tool_executions' in tables:
            print("✓ tool_executions table exists")
        else:
            print("✗ tool_executions table missing")
        
        if 'agent_memories' in tables:
            print("✓ agent_memories table exists")
        else:
            print("✗ agent_memories table missing")
        
    finally:
        db.close()


def main():
    """Run migration."""
    print("=" * 60)
    print("Toolset System Database Migration")
    print("=" * 60)
    
    try:
        create_tables()
        verify_tables()
        
        print("\n" + "=" * 60)
        print("Migration completed successfully!")
        print("=" * 60)
        
    except Exception as e:
        print(f"\n✗ Migration failed: {e}")
        sys.exit(1)


if __name__ == "__main__":
    main()

