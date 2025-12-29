"""Test @everyone mention functionality in team chats."""
import pytest
from uuid import uuid4
from app.utils.message_parser import MessageParser
from app import models


def test_everyone_mention_extraction():
    """Test that @everyone is extracted from messages."""
    content = "@everyone please review this code"
    mentions = MessageParser.extract_mentions(content)
    assert 'everyone' in mentions


def test_everyone_mention_resolves_to_all_agents(db_session):
    """Test that @everyone resolves to all agents in conversation."""
    # Create a test conversation
    conversation = models.Conversation(
        title="Test Team Chat",
        conversation_type="team_chat"
    )
    db_session.add(conversation)
    db_session.flush()
    
    # Create test agents
    agent1 = models.Agent(
        name="Agent1",
        model="test/model",
        system_prompt="Test prompt 1"
    )
    agent2 = models.Agent(
        name="Agent2",
        model="test/model",
        system_prompt="Test prompt 2"
    )
    agent3 = models.Agent(
        name="Agent3",
        model="test/model",
        system_prompt="Test prompt 3"
    )
    db_session.add_all([agent1, agent2, agent3])
    db_session.flush()
    
    # Add agents as participants
    for agent in [agent1, agent2, agent3]:
        participant = models.Participant(
            conversation_id=conversation.id,
            participant_type="agent",
            participant_id=agent.id
        )
        db_session.add(participant)
    db_session.commit()
    
    # Test @everyone resolves to all agents
    mentions = {'everyone'}
    resolved_agents = MessageParser.resolve_agent_mentions(
        mentions, conversation.id, db_session
    )
    
    assert len(resolved_agents) == 3
    agent_ids = {agent.id for agent in resolved_agents}
    assert agent1.id in agent_ids
    assert agent2.id in agent_ids
    assert agent3.id in agent_ids


def test_mixed_mentions_with_everyone(db_session):
    """Test that @everyone can be combined with specific mentions."""
    # Create a test conversation
    conversation = models.Conversation(
        title="Test Team Chat",
        conversation_type="team_chat"
    )
    db_session.add(conversation)
    db_session.flush()
    
    # Create test agents
    agent1 = models.Agent(
        name="Agent1",
        model="test/model",
        system_prompt="Test prompt 1"
    )
    agent2 = models.Agent(
        name="Agent2",
        model="test/model",
        system_prompt="Test prompt 2"
    )
    db_session.add_all([agent1, agent2])
    db_session.flush()
    
    # Add agents as participants
    for agent in [agent1, agent2]:
        participant = models.Participant(
            conversation_id=conversation.id,
            participant_type="agent",
            participant_id=agent.id
        )
        db_session.add(participant)
    db_session.commit()
    
    # Test that @everyone overrides specific mentions and returns all agents
    content = "@everyone and @Agent1 please help"
    mentions = MessageParser.extract_mentions(content)
    resolved_agents = MessageParser.resolve_agent_mentions(
        mentions, conversation.id, db_session
    )
    
    # Should return all agents when @everyone is present
    assert len(resolved_agents) == 2


def test_everyone_case_insensitive(db_session):
    """Test that @everyone is case-insensitive."""
    conversation = models.Conversation(
        title="Test Team Chat",
        conversation_type="team_chat"
    )
    db_session.add(conversation)
    db_session.flush()
    
    agent = models.Agent(
        name="TestAgent",
        model="test/model",
        system_prompt="Test"
    )
    db_session.add(agent)
    db_session.flush()
    
    participant = models.Participant(
        conversation_id=conversation.id,
        participant_type="agent",
        participant_id=agent.id
    )
    db_session.add(participant)
    db_session.commit()
    
    # Test various cases
    for mention_text in ['everyone', 'Everyone', 'EVERYONE', 'EvErYoNe']:
        mentions = {mention_text}
        resolved_agents = MessageParser.resolve_agent_mentions(
            mentions, conversation.id, db_session
        )
        assert len(resolved_agents) == 1

