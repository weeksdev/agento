"""Message parser utilities for team chat @mentions."""
import re
from typing import List, Set, Tuple, Optional
from uuid import UUID
from sqlalchemy.orm import Session
from app.models import Agent, Participant


class MessageParser:
    """Parse messages for @mentions and extract mentioned entities."""
    
    # Pattern to match @mentions (word characters, hyphens, underscores)
    MENTION_PATTERN = re.compile(r'@([\w\-]+)')
    
    @staticmethod
    def extract_mentions(content: str) -> Set[str]:
        """
        Extract all @mentions from message content.
        
        Args:
            content: Message content to parse
            
        Returns:
            Set of mentioned names (without @ symbol)
        """
        mentions = MessageParser.MENTION_PATTERN.findall(content)
        return set(mentions)
    
    @staticmethod
    def resolve_agent_mentions(
        mentions: Set[str],
        conversation_id: UUID,
        db: Session
    ) -> List[Agent]:
        """
        Resolve @mentions to actual Agent objects in the conversation.
        Supports @everyone to mention all agents.
        
        Args:
            mentions: Set of mentioned names
            conversation_id: Conversation UUID
            db: Database session
            
        Returns:
            List of Agent objects that were mentioned and are in the conversation
        """
        if not mentions:
            return []
        
        # Get all agent participants in this conversation
        participants = db.query(Participant).filter(
            Participant.conversation_id == conversation_id,
            Participant.participant_type == "agent"
        ).all()
        
        agent_ids = [p.participant_id for p in participants]
        
        if not agent_ids:
            return []
        
        # Get agents by ID
        agents = db.query(Agent).filter(Agent.id.in_(agent_ids)).all()
        
        # Check for @everyone mention
        mention_lower = {m.lower() for m in mentions}
        if 'everyone' in mention_lower:
            # Return all agents in the conversation
            return agents
        
        # Match mentions to agent names (case-insensitive)
        mentioned_agents = []
        
        for agent in agents:
            # Check for exact match or fuzzy match
            agent_name_lower = agent.name.lower()
            agent_name_simple = re.sub(r'[^\w]', '', agent_name_lower)
            
            for mention in mention_lower:
                mention_simple = re.sub(r'[^\w]', '', mention)
                
                # Match if:
                # 1. Exact name match (case-insensitive)
                # 2. Mention is in agent name
                # 3. Simplified versions match
                if (mention == agent_name_lower or 
                    mention in agent_name_lower or
                    mention_simple == agent_name_simple or
                    mention_simple in agent_name_simple):
                    mentioned_agents.append(agent)
                    break
        
        return mentioned_agents
    
    @staticmethod
    def has_user_mention(content: str) -> bool:
        """
        Check if message mentions @user.
        
        Args:
            content: Message content
            
        Returns:
            True if @user is mentioned
        """
        mentions = MessageParser.extract_mentions(content)
        return 'user' in {m.lower() for m in mentions}
    
    @staticmethod
    def replace_mentions_with_display(
        content: str,
        agent_name_map: dict
    ) -> str:
        """
        Replace @mentions with formatted display names.
        
        Args:
            content: Original message content
            agent_name_map: Dict mapping mention names to display names
            
        Returns:
            Content with formatted mentions
        """
        def replace_mention(match):
            mention = match.group(1)
            display_name = agent_name_map.get(mention.lower(), mention)
            return f'@{display_name}'
        
        return MessageParser.MENTION_PATTERN.sub(replace_mention, content)
    
    @staticmethod
    def build_team_context(
        conversation_title: str,
        agents: List[Agent],
        user_name: str = "user"
    ) -> str:
        """
        Build team context description for agent prompts.
        
        Args:
            conversation_title: Title of the team chat
            agents: List of all agents in the team
            user_name: Name of the user
            
        Returns:
            Formatted team context string
        """
        agent_list = "\n".join([
            f"- @{agent.name} - {agent.model}"
            for agent in agents
        ])
        
        context = f"""You are in a team chat called "{conversation_title}"

Team Members:
- @{user_name} - The user who leads this team
{agent_list}

@mention Guidelines for Team Collaboration:

1. @mention OTHER AGENTS when you need their specific input or expertise:
   ✅ "@SecurityExpert what's your take on this authentication approach?"
   ✅ "@DatabaseExpert can you check if this query is optimized?"
   ✅ "@Tester this needs edge case testing"
   Use @mentions freely to collaborate and bring in relevant expertise!

2. @mention the USER when reporting back or asking them something:
   ✅ "@{user_name} I've completed the code review, found 3 issues"
   ✅ "@{user_name} should I proceed with this refactoring?"

3. Use @everyone SPARINGLY - only for critical team-wide alerts:
   ✅ "@everyone critical security vulnerability found, need immediate attention"
   ❌ "@everyone hi" or "@everyone I agree" - Just respond normally instead
   
4. Respond WITHOUT mentions when:
   - Answering a general question
   - Adding to discussion
   - Agreeing/disagreeing
   - Introducing yourself
   Example: "I'm a code review specialist. Happy to help with quality!"

Remember: You're in a collaborative team. Jump into conversations when you have relevant expertise, 
and @mention teammates when you need their specific input. Don't be shy about collaborating!

Team Chat Guidelines:
- Respond naturally, like in a team meeting
- Only @mention someone if you have a specific question FOR THEM
- Most responses don't need @mentions at all
- Be concise and collaborative
- Build on what others have said
"""
        return context


class MentionValidator:
    """Validate and sanitize @mentions."""
    
    @staticmethod
    def validate_mention_limits(mentions: Set[str], max_mentions: int = 5) -> Tuple[bool, Optional[str]]:
        """
        Validate that mention count is within limits.
        
        Args:
            mentions: Set of mentions
            max_mentions: Maximum allowed mentions
            
        Returns:
            Tuple of (is_valid, error_message)
        """
        if len(mentions) > max_mentions:
            return False, f"Too many mentions. Maximum {max_mentions} agents can be mentioned at once."
        return True, None
    
    @staticmethod
    def prevent_mention_loops(
        content: str,
        sender_agent_id: Optional[UUID],
        agents: List[Agent]
    ) -> bool:
        """
        Prevent agents from mentioning themselves.
        
        Args:
            content: Message content
            sender_agent_id: ID of the sending agent (if agent)
            agents: List of mentioned agents
            
        Returns:
            True if valid, False if agent mentions itself
        """
        if sender_agent_id is None:
            return True  # User can mention anyone
        
        # Check if sender agent is in mentioned agents
        for agent in agents:
            if agent.id == sender_agent_id:
                return False
        
        return True

