"""Main FastAPI application."""
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.config import settings
from app.database import init_db
from app.routers import chat, conversations, agents, users, websocket, llm, team_chat, tools

# Create FastAPI app
app = FastAPI(
    title="Multi-Agent Chat Platform",
    description="A platform for human-agent and agent-agent communication",
    version="1.0.0"
)

# Configure CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.CORS_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include routers
app.include_router(chat.router)
app.include_router(conversations.router)
app.include_router(agents.router)
app.include_router(users.router)
app.include_router(websocket.router)
app.include_router(llm.router)
app.include_router(team_chat.router)
app.include_router(tools.router)


@app.on_event("startup")
async def startup_event():
    """Initialize database and tools on startup."""
    print("Initializing database...")
    init_db()
    print("Database initialized!")
    
    # Initialize toolsets
    print("Initializing toolsets...")
    from app.llm import tools as tools_module  # Import to trigger registration
    from app.llm.tools.registry import tool_registry
    registered_toolsets = tool_registry.get_all_toolsets()
    print(f"Registered {len(registered_toolsets)} toolsets:")
    for name, toolset in registered_toolsets.items():
        print(f"  - {toolset.name}: {len(toolset.get_tools())} tools")
    print("Toolsets initialized!")


@app.get("/")
async def root():
    """Root endpoint."""
    return {
        "message": "Multi-Agent Chat Platform API",
        "version": "1.0.0",
        "docs": "/docs"
    }


@app.get("/health")
async def health_check():
    """Health check endpoint."""
    return {"status": "healthy"}


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(
        "app.main:app",
        host=settings.HOST,
        port=settings.PORT,
        reload=settings.DEBUG
    )

