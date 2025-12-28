"""Migration script to add team_chat conversation type."""
import sys
import os

# Add parent directory to path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'backend'))

from app.database import engine
from sqlalchemy import text


def migrate_team_chat():
    """Add team_chat to conversation_type constraint."""
    print("Migrating database to support team_chat...")
    
    with engine.connect() as conn:
        # Drop old constraint
        print("1. Dropping old conversation_type constraint...")
        conn.execute(text("""
            ALTER TABLE conversations 
            DROP CONSTRAINT IF EXISTS check_conversation_type;
        """))
        conn.commit()
        
        # Add new constraint with team_chat
        print("2. Adding new conversation_type constraint with team_chat...")
        conn.execute(text("""
            ALTER TABLE conversations
            ADD CONSTRAINT check_conversation_type
            CHECK (conversation_type IN ('human_agent', 'agent_agent', 'multi_party', 'team_chat'));
        """))
        conn.commit()
        
        print("✅ Migration complete! Database now supports team_chat conversations.")


if __name__ == "__main__":
    migrate_team_chat()

