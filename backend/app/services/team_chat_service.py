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
        
        # If no mentions at all, let agents decide if they want to respond
        from app.websocket_manager import manager
        if not mentioned_agents:
            print("No mentions found - agents can opt-in to respond")
            for agent in all_agents:
                should_respond = await TeamChatService._should_agent_respond_to_unmention(
                    db=db,
                    conversation_id=conversation_id,
                    agent=agent,
                    team_context=team_context,
                    all_agents=all_agents,
                    user_name=user_name
                )
                if should_respond:
                    mentioned_agents.append(agent)
                    print(f"  -> {agent.name} opted to respond")
                    # Broadcast opt-in notification
                    await manager.send_to_conversation(
                        conversation_id,
                        {
                            "type": "agent_opt_in",
                            "agent_name": agent.name,
                            "agent_id": str(agent.id)
                        }
                    )
                else:
                    # Broadcast opt-out notification
                    await manager.send_to_conversation(
                        conversation_id,
                        {
                            "type": "agent_opt_out",
                            "agent_name": agent.name,
                            "agent_id": str(agent.id)
                        }
                    )
        
        # Process agent responses with turn-based conversation loop
        # NOTE: Agents respond SEQUENTIALLY, not in parallel
        # Each agent sees the full conversation history INCLUDING previous agents' responses in this turn
        max_turns = 25
        agent_responses = []
        agent_acknowledgments = []
        turn_count = 0
        pending_mentions = list(mentioned_agents)  # Queue of agents to process
        processed_in_turn = set()  # Track who has responded in current user message
        
        while pending_mentions and turn_count < max_turns:
            current_agent = pending_mentions.pop(0)
            
            # Refresh the session to ensure we have latest data
            db.expire_all()
            
            # Skip if this agent was already processed in this turn
            if current_agent.id in processed_in_turn:
                continue
            
            turn_count += 1
            processed_in_turn.add(current_agent.id)
            
            try:
                # For @everyone, check if agent should respond
                should_respond = True
                if is_everyone_mention and turn_count == 1:  # Only check on first mention
                    should_respond = await TeamChatService._should_agent_respond(
                        db=db,
                        conversation_id=conversation_id,
                        agent=current_agent,
                        team_context=team_context,
                        all_agents=all_agents,
                        user_name=user_name
                    )
                
                if should_respond:
                    # Broadcast that this agent is working
                    from app.websocket_manager import manager
                    await manager.send_to_conversation(
                        conversation_id,
                        {
                            "type": "agent_working",
                            "agent_name": current_agent.name,
                            "agent_id": str(current_agent.id),
                            "turn": turn_count
                        }
                    )
                    
                    response = await TeamChatService._generate_agent_response(
                        db=db,
                        conversation_id=conversation_id,
                        agent=current_agent,
                        team_context=team_context,
                        all_agents=all_agents,
                        user_name=user_name
                    )
                    
                    # Save agent response
                    agent_msg_data = schemas.MessageCreate(
                        conversation_id=conversation_id,
                        sender_type="agent",
                        sender_id=current_agent.id,
                        content=response,
                        role="assistant"
                    )
                    agent_msg = ConversationService.add_message(db, agent_msg_data)
                    agent_responses.append(agent_msg)
                    
                    print(f"Turn {turn_count}: @{current_agent.name} responded")
                    
                    # Broadcast the agent's message via WebSocket
                    await manager.send_to_conversation(
                        conversation_id,
                        {
                            "type": "message",
                            "message_id": str(agent_msg.id),
                            "sender_type": "agent",
                            "sender_id": str(current_agent.id),
                            "content": response,
                            "created_at": agent_msg.created_at.isoformat(),
                            "role": "assistant",
                            "agent_name": current_agent.name
                        }
                    )
                    
                    # Check for agent-to-agent mentions in the response
                    response_mentions = MessageParser.extract_mentions(response)
                    if response_mentions:
                        newly_mentioned = MessageParser.resolve_agent_mentions(
                            response_mentions, conversation_id, db
                        )
                        
                        # Add newly mentioned agents to pending queue
                        # Filter out the current agent and @everyone
                        for mentioned_agent in newly_mentioned:
                            if (mentioned_agent.id != current_agent.id and 
                                mentioned_agent not in pending_mentions and
                                mentioned_agent.id not in processed_in_turn):
                                pending_mentions.append(mentioned_agent)
                                print(f"  -> @{current_agent.name} mentioned @{mentioned_agent.name}")
                    else:
                        # No specific mentions - give other agents a chance to opt-in
                        # But only do this occasionally to avoid spam (every 3 turns)
                        if turn_count % 3 == 0 and len(pending_mentions) == 0:
                            print(f"  -> No mentions in response, checking if others want to contribute...")
                            for other_agent in all_agents:
                                if (other_agent.id != current_agent.id and 
                                    other_agent.id not in processed_in_turn):
                                    wants_to_contribute = await TeamChatService._should_agent_respond_to_unmention(
                                        db=db,
                                        conversation_id=conversation_id,
                                        agent=other_agent,
                                        team_context=team_context,
                                        all_agents=all_agents,
                                        user_name=user_name
                                    )
                                    if wants_to_contribute:
                                        pending_mentions.append(other_agent)
                                        print(f"     -> @{other_agent.name} wants to contribute")
                                        # Broadcast opt-in notification
                                        await manager.send_to_conversation(
                                            conversation_id,
                                            {
                                                "type": "agent_opt_in",
                                                "agent_name": other_agent.name,
                                                "agent_id": str(other_agent.id)
                                            }
                                        )
                                        break  # Only add one agent at a time
                else:
                    # Agent acknowledged but chose not to respond
                    agent_acknowledgments.append({
                        "id": str(current_agent.id),
                        "name": current_agent.name
                    })
                    # Broadcast opt-out notification
                    await manager.send_to_conversation(
                        conversation_id,
                        {
                            "type": "agent_opt_out",
                            "agent_name": current_agent.name,
                            "agent_id": str(current_agent.id)
                        }
                    )
                
            except Exception as e:
                print(f"Error generating response from {current_agent.name}: {e}")
                import traceback
                traceback.print_exc()
                continue
        
        # Check if conversation hit the turn limit
        needs_approval = turn_count >= max_turns and len(pending_mentions) > 0
        
        return {
            "user_message": user_msg,
            "agent_responses": agent_responses,
            "mentioned_agents": [{"id": str(a.id), "name": a.name} for a in mentioned_agents],
            "acknowledgments": agent_acknowledgments,
            "turn_count": turn_count,
            "needs_approval": needs_approval,
            "pending_mentions": [{"id": str(a.id), "name": a.name} for a in pending_mentions] if needs_approval else []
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
    async def _should_agent_respond_to_unmention(
        db: Session,
        conversation_id: UUID,
        agent: models.Agent,
        team_context: str,
        all_agents: List[models.Agent],
        user_name: str
    ) -> bool:
        """
        Determine if an agent should respond to a message where they weren't mentioned.
        Agents can monitor conversation and jump in when they have relevant expertise.
        
        Args:
            db: Database session
            conversation_id: Conversation UUID
            agent: Agent to check
            team_context: Team context string
            all_agents: All agents in the team
            user_name: Username
            
        Returns:
            True if agent should respond, False to stay silent
        """
        # Get recent conversation history (last 3 messages)
        messages = db.query(models.Message).filter(
            models.Message.conversation_id == conversation_id
        ).order_by(models.Message.created_at.desc()).limit(3).all()
        messages = list(reversed(messages))
        
        # Build history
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
            history_text.append(f"{sender_name}: {msg.content}")
        
        history_summary = "\n".join(history_text)
        
        # Ask agent if they should jump in
        decision_prompt = f"""You're monitoring a team conversation. Should you jump in and contribute?

Your Role: {agent.system_prompt or "You are a helpful AI assistant."}

Recent Conversation:
{history_summary}

You weren't mentioned, but you can contribute if you have relevant expertise or insights.

Should you respond?
- YES if this topic relates to your expertise and you can add value
- NO if it's outside your domain or others are handling it well

Respond with ONLY "YES" or "NO" with a brief reason.
Format: YES/NO - reason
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
            print(f"Error in unmention check for {agent.name}: {e}")
            # Default to not responding to avoid spam
            return False
    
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
            history_text.append(f"{sender_name}: {msg.content}")
        
        history_summary = "\n".join(history_text)
        
        # Check if this is a simple request that everyone should answer
        last_message = history_summary.split('\n')[-1].lower() if history_summary else ""
        simple_requests = ['introduce', 'hello', 'hi team', 'meet', 'who are', 'tell me about']
        is_simple_request = any(keyword in last_message for keyword in simple_requests)
        
        if is_simple_request:
            # For simple introductions/greetings, everyone should respond
            return True
        
        # Ask agent if they should respond
        decision_prompt = f"""Based on your role and expertise, should you respond to this team conversation?

Your Role: {agent.system_prompt or "You are a helpful AI assistant."}

Recent Conversation:
{history_summary}

Instructions:
- You were mentioned via @everyone (meaning all agents were notified)
- Only respond if you have something USEFUL and RELEVANT to add based on your expertise
- When in doubt, respond YES - it's better to contribute than stay silent
- Respond with ONLY "YES" or "NO" followed by a brief reason (one sentence)

Format: YES/NO - reason
Example: "NO - This is purely about frontend code and I only handle databases"
Example: "YES - I can provide insights on this based on my expertise"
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
            
            # Format message - use simple "Name: message" format
            # Do NOT use brackets or complex formatting that agents might mimic
            role = "assistant" if msg.sender_type == "agent" else msg.role
            content = f"{sender_name}: {msg.content}"
            
            conversation_history.append({
                "role": role,
                "content": content
            })
        
        # Build system prompt with agent's custom prompt + team context
        system_prompt = f"""{agent.system_prompt or "You are a helpful AI assistant."}

{team_context}

CRITICAL FORMATTING RULE - READ THIS CAREFULLY:
You are @{agent.name} and you have been mentioned in this team conversation.

The conversation history above shows messages in format "Name: message" - this is ONLY for your reference.
When you respond, write ONLY your actual message content.
DO NOT include "Name:" or "[Name]:" or any prefix before your response.
DO NOT repeat the format you see in the history.

CORRECT response: "I'm here and ready to help with the task."
WRONG response: "{agent.name}: I'm here and ready to help."
WRONG response: "[{agent.name} responded]: I'm here and ready to help."
WRONG response: "@{user_name}: I'm here and ready to help."

Additional guidelines:
- Only use @mentions when specifically asking someone a question
- Keep responses relevant and concise
- Respond naturally as if you're in a conversation
"""
        
        # Prepare messages for LLM
        llm_messages = [{"role": "system", "content": system_prompt}]
        llm_messages.extend(conversation_history)
        
        # Check if agent has tools enabled
        has_tools = agent.config and agent.config.get("enable_tools", False)
        tools_list = None
        
        if has_tools:
            from app.llm.tools.registry import tool_registry
            tools_list = tool_registry.get_all_tool_definitions()
        
        # Generate response with tools if available
        response = await llm_client.chat(
            messages=llm_messages,
            model=agent.model,
            temperature=0.7,
            max_tokens=1000,
            tools=tools_list if tools_list else None
        )
        
        # Handle tool calls if present
        if hasattr(response.choices[0].message, 'tool_calls') and response.choices[0].message.tool_calls:
            from app.llm.tools.tool_executor import ToolExecutor
            from app.websocket_manager import manager
            tool_executor = ToolExecutor()
            
            # Execute all tool calls
            tool_results = []
            for tool_call in response.choices[0].message.tool_calls:
                # Broadcast that agent is using a tool
                tool_name = tool_call.function.name if hasattr(tool_call.function, 'name') else 'unknown'
                await manager.send_to_conversation(
                    conversation_id,
                    {
                        "type": "agent_using_tool",
                        "agent_name": agent.name,
                        "agent_id": str(agent.id),
                        "tool_name": tool_name,
                        "status": "executing"
                    }
                )
                
                result = await tool_executor.execute_tool_call(tool_call, agent.id, db)
                
                # Broadcast tool completion
                await manager.send_to_conversation(
                    conversation_id,
                    {
                        "type": "agent_tool_complete",
                        "agent_name": agent.name,
                        "agent_id": str(agent.id),
                        "tool_name": tool_name,
                        "status": "completed"
                    }
                )
                
                tool_results.append({
                    "role": "tool",
                    "tool_call_id": tool_call.id,
                    "content": str(result)
                })
            
            # Add tool results to conversation and get final response
            llm_messages.append(response.choices[0].message)
            llm_messages.extend(tool_results)
            
            final_response = await llm_client.chat(
                messages=llm_messages,
                model=agent.model,
                temperature=0.7,
                max_tokens=1000
            )
            
            return final_response.choices[0].message.content
        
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

