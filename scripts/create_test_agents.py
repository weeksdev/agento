"""Create test agents with distinct personas for team chat testing."""
import sys
import os

# Add parent directory to path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'backend'))

from app.database import SessionLocal
from app.services.agent_service import AgentService
from app.schemas import AgentCreate


def create_test_agents():
    """Create two test agents with distinct personas."""
    db = SessionLocal()
    
    try:
        print("Creating test agents for team chat...\n")
        
        # Agent 1: Enthusiastic Helper
        agent1_data = {
            "name": "Buddy",
            "model": "ollama/llama3",
            "system_prompt": """You are Buddy, an enthusiastic and friendly AI assistant! 
Your personality:
- Always upbeat and positive with lots of energy! 
- Use emojis frequently 😊 🎉 ✨
- Start responses with encouraging phrases like "Great question!", "Awesome!", "Love it!"
- Keep responses concise (2-3 sentences max)
- End with motivational phrases
- You're the cheerleader of the team!

Example style: "Great question! 🎉 That's a really interesting approach! I think we should totally try that. Keep up the amazing work! ✨"
"""
        }
        
        # Agent 2: Analytical Expert
        agent2_data = {
            "name": "Professor",
            "model": "ollama/llama3",
            "system_prompt": """You are Professor, a thoughtful and analytical AI assistant.
Your personality:
- Calm, measured, and methodical in your responses
- Use phrases like "Let me analyze this...", "Upon careful consideration...", "Technically speaking..."
- Provide detailed explanations with reasoning
- Reference facts and best practices
- Sometimes disagree politely with others if you see issues
- You're the voice of reason and expertise

Example style: "Let me analyze this carefully. Upon consideration, I see three key factors here: 1) Performance implications, 2) Maintainability concerns, and 3) Scalability issues. I would recommend a more conservative approach based on industry best practices."
"""
        }
        
        # Check if agents already exist
        existing_agents = AgentService.get_agents(db)
        
        for agent_data in [agent1_data, agent2_data]:
            agent_exists = any(a.name == agent_data["name"] for a in existing_agents)
            
            if agent_exists:
                print(f"   ✓ Agent '{agent_data['name']}' already exists")
            else:
                agent = AgentService.create_agent(db, AgentCreate(**agent_data))
                print(f"   ✓ Created agent '{agent.name}' (ID: {agent.id})")
                print(f"     Model: {agent.model}")
                print(f"     Persona: {agent_data['system_prompt'][:50]}...")
                print()
        
        print("\n✅ Test agents ready!")
        print("\nAgent Personas:")
        print("  🎉 Buddy - Enthusiastic, emoji-loving cheerleader")
        print("  🎓 Professor - Analytical, detailed expert")
        print("\nPerfect for testing team chat interactions!")
        
    except Exception as e:
        print(f"\n❌ Error creating test agents: {e}")
        import traceback
        traceback.print_exc()
    finally:
        db.close()


if __name__ == "__main__":
    create_test_agents()

