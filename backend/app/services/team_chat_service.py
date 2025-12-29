"""Team chat service for managing multi-agent conversations with @mentions."""
from typing import List, Dict, Any, Optional
from uuid import UUID
from sqlalchemy.orm import Session
from app import models, schemas
from app.utils.message_parser import MessageParser, MentionValidator
from app.services.conversation_service import ConversationService
from app.llm.client import llm_client


class TeamChatService:
    """Service for managing team chats with @mention support."""
    
    @staticmethod
    def create_team_chat(
        db: Session,
        title: str,
        user_id: UUID,
        agent_ids: List[UUID]
    ) -> models.Conversation:
        """
        Create a new team chat conversation.
        
        Args:
            db: Database session
            title: Team chat title
            user_id: User ID who creates the team
            agent_ids: List of agent IDs to add to team
            
        Returns:
            Created Conversation object
        """
        # Validate agents exist
        agents = db.query(models.Agent).filter(models.Agent.id.in_(agent_ids)).all()
        if len(agents) != len(agent_ids):
            raise ValueError("One or more agents not found")
        
        # Build participants list
        participants = [schemas.ParticipantInfo(type="user", id=user_id)]
        participants.extend([schemas.ParticipantInfo(type="agent", id=agent_id) for agent_id in agent_ids])
        
        # Create conversation
        conversation_data = schemas.ConversationCreate(
            title=title,
            conversation_type="team_chat",
            participants=participants
        )
        
        return ConversationService.create_conversation(db, conversation_data)
    
    @staticmethod
    def get_team_participants(
        db: Session,
        conversation_id: UUID
    ) -> Dict[str, Any]:
        """
        Get all participants in a team chat with their details.
        
        Args:
            db: Database session
            conversation_id: Conversation UUID
            
        Returns:
            Dict with user and agents lists
        """
        participants = db.query(models.Participant).filter(
            models.Participant.conversation_id == conversation_id
        ).all()
        
        result = {"user": None, "agents": []}
        
        for participant in participants:
            if participant.participant_type == "user":
                user = db.query(models.User).filter(
                    models.User.id == participant.participant_id
                ).first()
                if user:
                    result["user"] = {
                        "id": str(user.id),
                        "username": user.username,
                        "type": "user"
                    }
            else:  # agent
                agent = db.query(models.Agent).filter(
                    models.Agent.id == participant.participant_id
                ).first()
                if agent:
                    result["agents"].append({
                        "id": str(agent.id),
                        "name": agent.name,
                        "model": agent.model,
                        "type": "agent"
                    })
        
        return result
    
    @staticmethod
    async def process_team_message(
        db: Session,
        conversation_id: UUID,
        user_message: str,
        user_id: UUID
    ) -> Dict[str, Any]:
        """
        Process a message in team chat and generate responses from mentioned agents.
        
        Args:
            db: Database session
            conversation_id: Conversation UUID
            user_message: Message content from user
            user_id: User ID who sent the message
            
        Returns:
            Dict with user message and agent responses
        """
        # Get conversation
        conversation = db.query(models.Conversation).filter(
            models.Conversation.id == conversation_id
        ).first()
        
        if not conversation or conversation.conversation_type != "team_chat":
            raise ValueError("Invalid team chat conversation")
        
        # Parse @mentions
        mentions = MessageParser.extract_mentions(user_message)
        
        # Validate mention limits
        is_valid, error = MentionValidator.validate_mention_limits(mentions)
        if not is_valid:
            raise ValueError(error)
        
        # Resolve mentions to agents
        mentioned_agents = MessageParser.resolve_agent_mentions(mentions, conversation_id, db)
        
        # If no mentions, don't trigger any agents
        if not mentioned_agents:
            # Just save the user message
            user_msg_data = schemas.MessageCreate(
                conversation_id=conversation_id,
                sender_type="user",
                sender_id=user_id,
                content=user_message,
                role="user"
            )
            user_msg = ConversationService.add_message(db, user_msg_data)
            
            return {
                "user_message": user_msg,
                "agent_responses": [],
                "mentioned_agents": []
            }
        
        # Save user message first
        user_msg_data = schemas.MessageCreate(
            conversation_id=conversation_id,
            sender_type="user",
            sender_id=user_id,
            content=user_message,
            role="user",
            extra_data={"mentioned_agents": [str(a.id) for a in mentioned_agents]}
        )
        user_msg = ConversationService.add_message(db, user_msg_data)
        
        # Get all agents for team context
        all_agents = TeamChatService._get_all_agents_in_conversation(db, conversation_id)
        
        # Get user info for context
        user = db.query(models.User).filter(models.User.id == user_id).first()
        user_name = user.username if user else "user"
        
        # Build team context
        team_context = MessageParser.build_team_context(
            conversation.title or "Team Chat",
            all_agents,
            user_name
        )
        
        # Check if this is an @everyone mention
        is_everyone_mention = 'everyone' in {m.lower() for m in mentions}
        
        # Generate responses from mentioned agents sequentially
        agent_responses = []
        agent_acknowledgments = []  # Track agents who saw but didn't respond
        
        for agent in mentioned_agents:
            try:
                # For @everyone, check if agent should respond
                should_respond = True
                if is_everyone_mention:
                    should_respond = await TeamChatService._should_agent_respond(
                        db=db,
                        conversation_id=conversation_id,
                        agent=agent,
                        team_context=team_context,
                        all_agents=all_agents,
                        user_name=user_name
                    )
                
                if should_respond:
                    response = await TeamChatService._generate_agent_response(
                        db=db,
                        conversation_id=conversation_id,
                        agent=agent,
                        team_context=team_context,
                        all_agents=all_agents,
                        user_name=user_name
                    )
                    
                    # Save agent response
                    agent_msg_data = schemas.MessageCreate(
                        conversation_id=conversation_id,
                        sender_type="agent",
                        sender_id=agent.id,
                        content=response,
                        role="assistant"
                    )
                    agent_msg = ConversationService.add_message(db, agent_msg_data)
                    agent_responses.append(agent_msg)
                    
                    # Check for agent-to-agent mentions in the response
                    response_mentions = MessageParser.extract_mentions(response)
                    if response_mentions:
                        mentioned_by_agent = MessageParser.resolve_agent_mentions(
                            response_mentions, conversation_id, db
                        )
                        # Filter out agents who already responded and the responding agent itself
                        responding_agent_ids = {msg.sender_id for msg in agent_responses}
                        new_mentions = [a for a in mentioned_by_agent 
                                      if a.id not in responding_agent_ids and a.id != agent.id]
                        
                        # Generate responses from newly mentioned agents
                        for mentioned_agent in new_mentions:
                            try:
                                follow_up = await TeamChatService._generate_agent_response(
                                    db=db,
                                    conversation_id=conversation_id,
                                    agent=mentioned_agent,
                                    team_context=team_context,
                                    all_agents=all_agents,
                                    user_name=user_name
                                )
                                
                                follow_up_msg_data = schemas.MessageCreate(
                                    conversation_id=conversation_id,
                                    sender_type="agent",
                                    sender_id=mentioned_agent.id,
                                    content=follow_up,
                                    role="assistant"
                                )
                                follow_up_msg = ConversationService.add_message(db, follow_up_msg_data)
                                agent_responses.append(follow_up_msg)
                            except Exception as e:
                                print(f"Error in follow-up response from {mentioned_agent.name}: {e}")
                                continue
                else:
                    # Agent acknowledged but chose not to respond
                    agent_acknowledgments.append({
                        "id": str(agent.id),
                        "name": agent.name
                    })
                
            except Exception as e:
                print(f"Error generating response from {agent.name}: {e}")
                # Continue with other agents even if one fails
                continue
        
        return {
            "user_message": user_msg,
            "agent_responses": agent_responses,
            "mentioned_agents": [{"id": str(a.id), "name": a.name} for a in mentioned_agents],
            "acknowledgments": agent_acknowledgments
        }
    
    @staticmethod
    def _get_all_agents_in_conversation(
        db: Session,
        conversation_id: UUID
    ) -> List[models.Agent]:
        """Get all agents participating in the conversation."""
        participants = db.query(models.Participant).filter(
            models.Participant.conversation_id == conversation_id,
            models.Participant.participant_type == "agent"
        ).all()
        
        agent_ids = [p.participant_id for p in participants]
        return db.query(models.Agent).filter(models.Agent.id.in_(agent_ids)).all()
    
    @staticmethod
    async def _should_agent_respond(
        db: Session,
        conversation_id: UUID,
        agent: models.Agent,
        team_context: str,
        all_agents: List[models.Agent],
        user_name: str
    ) -> bool:
        """
        Determine if an agent should respond to an @everyone mention.
        
        Args:
            db: Database session
            conversation_id: Conversation UUID
            agent: Agent to check
            team_context: Team context string
            all_agents: All agents in the team
            user_name: Username
            
        Returns:
            True if agent should respond, False if they should just acknowledge
        """
        # Get recent conversation history
        messages = db.query(models.Message).filter(
            models.Message.conversation_id == conversation_id
        ).order_by(models.Message.created_at.desc()).limit(5).all()
        messages = list(reversed(messages))
        
        # Build abbreviated history
        history_text = []
        for msg in messages:
            if msg.sender_type == "user":
                sender_name = user_name
            elif msg.sender_type == "agent":
                sender_agent = db.query(models.Agent).filter(
                    models.Agent.id == msg.sender_id
                ).first()
                sender_name = sender_agent.name if sender_agent else "Agent"
            else:
                sender_name = "System"
            history_text.append(f"@{sender_name}: {msg.content}")
        
        history_summary = "\n".join(history_text)
        
        # Ask agent if they should respond
        decision_prompt = f"""Based on your role and expertise, should you respond to this team conversation?

Your Role: {agent.system_prompt or "You are a helpful AI assistant."}

Recent Conversation:
{history_summary}

Instructions:
- You were mentioned via @everyone (meaning all agents were notified)
- Only respond if you have something USEFUL and RELEVANT to add based on your expertise
- If the topic is outside your expertise or others have covered it well, you can skip
- Respond with ONLY "YES" or "NO" followed by a brief reason (one sentence)

Format: YES/NO - reason
Example: "NO - This is outside my area of expertise as a code reviewer"
Example: "YES - I can provide security insights on this authentication approach"
"""
        
        try:
            response = await llm_client.chat(
                messages=[{"role": "user", "content": decision_prompt}],
                model=agent.model,
                temperature=0.3,
                max_tokens=100
            )
            
            decision = response.choices[0].message.content.strip().upper()
            return decision.startswith("YES")
            
        except Exception as e:
            print(f"Error in should_respond check for {agent.name}: {e}")
            # Default to responding if check fails
            return True
    
    @staticmethod
    async def _generate_agent_response(
        db: Session,
        conversation_id: UUID,
        agent: models.Agent,
        team_context: str,
        all_agents: List[models.Agent],
        user_name: str
    ) -> str:
        """
        Generate a response from a specific agent.
        
        Args:
            db: Database session
            conversation_id: Conversation UUID
            agent: Agent to generate response from
            team_context: Team context string
            all_agents: All agents in the team
            user_name: Username
            
        Returns:
            Generated response content
        """
        # Get conversation history
        messages = db.query(models.Message).filter(
            models.Message.conversation_id == conversation_id
        ).order_by(models.Message.created_at).all()
        
        # Build conversation history with proper attribution
        conversation_history = []
        
        for msg in messages:
            # Determine sender name
            if msg.sender_type == "user":
                sender_name = user_name
            elif msg.sender_type == "agent":
                sender_agent = db.query(models.Agent).filter(
                    models.Agent.id == msg.sender_id
                ).first()
                sender_name = sender_agent.name if sender_agent else "Agent"
            else:
                sender_name = "System"
            
            # Format message with attribution
            role = "assistant" if msg.sender_type == "agent" else msg.role
            content = f"@{sender_name}: {msg.content}"
            
            conversation_history.append({
                "role": role,
                "content": content
            })
        
        # Build system prompt with agent's custom prompt + team context
        system_prompt = f"""{agent.system_prompt or "You are a helpful AI assistant."}

{team_context}

Current Situation:
You (@{agent.name}) have been mentioned and should respond to the conversation above.
Provide your response directly - you don't need to @mention anyone unless you specifically need input from another team member.
Only use @mentions when you're asking a question or requesting help from specific agents or the user.
"""
        
        # Prepare messages for LLM
        llm_messages = [{"role": "system", "content": system_prompt}]
        llm_messages.extend(conversation_history)
        
        # Generate response
        response = await llm_client.chat(
            messages=llm_messages,
            model=agent.model,
            temperature=0.7,
            max_tokens=1000
        )
        
        # Extract response content
        if hasattr(response, 'choices') and len(response.choices) > 0:
            return response.choices[0].message.content
        
        return "I'm not sure how to respond to that."
    
    @staticmethod
    def get_team_chat_history(
        db: Session,
        conversation_id: UUID,
        limit: int = 50
    ) -> List[Dict[str, Any]]:
        """
        Get formatted team chat history with sender names.
        
        Args:
            db: Database session
            conversation_id: Conversation UUID
            limit: Maximum messages to return
            
        Returns:
            List of formatted messages with sender info
        """
        messages = db.query(models.Message).filter(
            models.Message.conversation_id == conversation_id
        ).order_by(models.Message.created_at.desc()).limit(limit).all()
        
        messages.reverse()  # Oldest first
        
        formatted_messages = []
        for msg in messages:
            # Get sender info
            sender_info = {"type": msg.sender_type}
            
            if msg.sender_type == "user":
                user = db.query(models.User).filter(
                    models.User.id == msg.sender_id
                ).first()
                sender_info["name"] = user.username if user else "User"
                sender_info["id"] = str(msg.sender_id)
            elif msg.sender_type == "agent":
                agent = db.query(models.Agent).filter(
                    models.Agent.id == msg.sender_id
                ).first()
                sender_info["name"] = agent.name if agent else "Agent"
                sender_info["model"] = agent.model if agent else None
                sender_info["id"] = str(msg.sender_id)
            else:
                sender_info["name"] = "System"
            
            formatted_messages.append({
                "id": str(msg.id),
                "content": msg.content,
                "sender": sender_info,
                "created_at": msg.created_at.isoformat(),
                "extra_data": msg.extra_data
            })
        
        return formatted_messages

