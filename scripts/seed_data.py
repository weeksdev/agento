"""Seed the database with initial data."""
import sys
import os

# Add parent directory to path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'backend'))

from app.database import SessionLocal, init_db
from app.services.agent_service import AgentService
from app.services.user_service import UserService
from app.schemas import AgentCreate, UserCreate


def seed_database():
    """Seed database with initial agents and users."""
    # Initialize database tables first
    print("Initializing database tables...")
    init_db()
    print("✅ Database tables created!\n")
    
    db = SessionLocal()
    
    try:
        print("Seeding database...")
        
        # Create demo user
        print("\n1. Creating demo user...")
        try:
            user = UserService.get_user_by_username(db, "demo_user")
            print(f"   ✓ User 'demo_user' already exists (ID: {user.id})")
        except:
            user = UserService.create_user(
                db,
                UserCreate(username="demo_user", email="demo@example.com")
            )
            print(f"   ✓ Created user 'demo_user' (ID: {user.id})")
        
        # Create sample agents
        print("\n2. Creating sample agents...")
        
        agents_to_create = [
            {
                "name": "Llama 3 Assistant",
                "model": "ollama/llama3",
                "system_prompt": "You are a helpful AI assistant. Be concise, friendly, and informative."
            },
            {
                "name": "Yi Coder 9B",
                "model": "ollama/yi-coder",
                "system_prompt": "You are Yi Coder, an expert coding assistant supporting 52 programming languages. Help users write clean, efficient, and well-documented code with detailed explanations."
            },
            {
                "name": "Code Llama",
                "model": "ollama/codellama",
                "system_prompt": "You are Code Llama by Meta, a specialized code generation assistant. Focus on providing accurate, optimized code solutions with clear explanations."
            },
            {
                "name": "DeepSeek Coder",
                "model": "ollama/deepseek-coder",
                "system_prompt": "You are DeepSeek Coder, an advanced coding assistant. Provide detailed explanations and high-quality code with best practices."
            },
            {
                "name": "Qwen 2.5 Coder",
                "model": "ollama/qwen2.5-coder",
                "system_prompt": "You are Qwen 2.5 Coder, a powerful coding assistant. Help with code generation, debugging, and optimization across multiple programming languages."
            },
            {
                "name": "Llama 2 Assistant",
                "model": "ollama/llama2",
                "system_prompt": "You are a helpful and friendly AI assistant. Provide clear and concise answers."
            },
        ]
        
        created_agents = []
        for agent_data in agents_to_create:
            # Check if agent exists
            existing_agents = AgentService.get_agents(db)
            agent_exists = any(a.name == agent_data["name"] for a in existing_agents)
            
            if agent_exists:
                print(f"   ✓ Agent '{agent_data['name']}' already exists")
            else:
                agent = AgentService.create_agent(
                    db,
                    AgentCreate(**agent_data)
                )
                created_agents.append(agent)
                print(f"   ✓ Created agent '{agent.name}' (ID: {agent.id})")
                print(f"     Model: {agent.model}")
                print(f"     API Key: {agent.api_key}")
        
        print("\n✅ Database seeding complete!")
        print("\nYou can now:")
        print("1. Start the backend: cd backend && python -m uvicorn app.main:app --reload")
        print("2. Start the frontend: cd frontend && npm run dev")
        print("3. Open http://localhost:5173 in your browser")
        
    except Exception as e:
        print(f"\n❌ Error seeding database: {e}")
        import traceback
        traceback.print_exc()
    finally:
        db.close()


if __name__ == "__main__":
    seed_database()

