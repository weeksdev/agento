import { useEffect, useState, useCallback, useRef } from 'react';
import { useQuery, useMutation, useQueryClient } from '@tanstack/react-query';
import { Sidebar } from './components/Sidebar';
import { ChatWindow } from './components/ChatWindow';
import { ConversationList } from './components/ConversationList';
import { SystemPromptModal } from './components/SystemPromptModal';
import { CreateTeamChatModal } from './components/CreateTeamChatModal';
import { TeamChatWindow } from './components/TeamChatWindow';
import { CreateAgentModal } from './components/CreateAgentModal';
import { useChatStore } from './store/chatStore';
import { useWebSocket } from './hooks/useWebSocket';
import {
  getAgents,
  createUser,
  getUserByUsername,
  createConversation,
  getConversations,
  getConversationMessages,
  sendMessage,
  createTeamChat,
  sendTeamMessage,
  getTeamMessages,
  getTeamParticipants,
  listTeamChats,
} from './lib/api';
import type { WSMessage, Agent, Conversation } from './types';

function App() {
  const queryClient = useQueryClient();
  const {
    currentUser,
    selectedAgent,
    activeConversation,
    messages,
    streamingMessage,
    isTyping,
    notice,
    setCurrentUser,
    setSelectedAgent,
    setActiveConversation,
    setMessages,
    addMessage,
    appendStreamingToken,
    completeStreamingMessage,
    setIsTyping,
    setNotice,
  } = useChatStore();

  const [isInitialized, setIsInitialized] = useState(false);
  const [showSystemPromptModal, setShowSystemPromptModal] = useState(false);
  const [showTeamChatModal, setShowTeamChatModal] = useState(false);
  const [showCreateAgentModal, setShowCreateAgentModal] = useState(false);
  const [activeTab, setActiveTab] = useState<'1-on-1' | 'team'>('1-on-1');
  const [activeTeamChat, setActiveTeamChat] = useState<any>(null);
  const [teamChatMessages, setTeamChatMessages] = useState<any[]>([]);
  const [teamChatParticipants, setTeamChatParticipants] = useState<any>(null);
  const [isSendingTeamMessage, setIsSendingTeamMessage] = useState(false);
  const [workingAgents, setWorkingAgents] = useState<Array<{id: string, name: string}>>([]);
  const [acknowledgments, setAcknowledgments] = useState<Array<{id: string, name: string}>>([]);
  const loadedConversationId = useRef<string | null>(null);

  // Fetch agents
  const { data: agents = [] } = useQuery({
    queryKey: ['agents'],
    queryFn: getAgents,
  });

  // Fetch conversations
  const { data: conversations = [] } = useQuery({
    queryKey: ['conversations', currentUser?.id],
    queryFn: () => getConversations({ participant_id: currentUser?.id }),
    enabled: !!currentUser,
  });

  // Fetch team chats
  const { data: teamChatsData } = useQuery({
    queryKey: ['teamChats', currentUser?.id],
    queryFn: () => listTeamChats(currentUser!.id),
    enabled: !!currentUser,
  });
  const teamChats = teamChatsData?.team_chats || [];

  // Fetch messages for active conversation (only once per conversation)
  const { data: conversationMessages = [], isSuccess: messagesLoaded } = useQuery({
    queryKey: ['messages', activeConversation?.id],
    queryFn: () => getConversationMessages(activeConversation!.id),
    enabled: !!activeConversation,
    refetchOnWindowFocus: false,
    refetchOnMount: false,
    refetchOnReconnect: false,
    staleTime: Infinity, // Never refetch, rely on WebSocket for updates
  });

  // Load initial messages when conversation changes AND data is ready
  useEffect(() => {
    const currentConvId = activeConversation?.id;
    
    if (!currentConvId) {
      // No active conversation, clear messages
      loadedConversationId.current = null;
      setMessages([]);
      return;
    }
    
    // If this is a new conversation and data is loaded, set messages
    if (loadedConversationId.current !== currentConvId && messagesLoaded) {
      loadedConversationId.current = currentConvId;
      setMessages(conversationMessages);
    }
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [activeConversation?.id, messagesLoaded]); // Trigger when ID changes or data loads

  // WebSocket message handler
  const handleWebSocketMessage = useCallback(
    (message: WSMessage) => {
      console.log('WebSocket message:', message);

      switch (message.type) {
        case 'message':
          if (message.content) {
            addMessage({
              id: message.message_id!,
              conversation_id: activeConversation!.id,
              sender_type: message.sender_type as any,
              sender_id: message.sender_id || undefined,
              role: message.role as any,
              content: message.content,
              created_at: message.created_at!,
            });
          }
          break;

        case 'stream':
          if (message.is_complete) {
            completeStreamingMessage();
            setIsTyping(false);
          } else if (message.token) {
            appendStreamingToken(message.token);
          }
          break;

        case 'typing':
          setIsTyping(message.is_typing || false);
          break;

        case 'notice':
          if (message.content) {
            setNotice(message.content);
          }
          break;
      }
    },
    [
      activeConversation,
      addMessage,
      appendStreamingToken,
      completeStreamingMessage,
      setIsTyping,
      setNotice,
    ]
  );

  const handleWebSocketConnect = useCallback(() => {
    console.log('Connected to WebSocket');
  }, []);

  const handleWebSocketDisconnect = useCallback(() => {
    console.log('Disconnected from WebSocket');
  }, []);

  // WebSocket connection
  useWebSocket(activeConversation?.id || null, {
    onMessage: handleWebSocketMessage,
    onConnect: handleWebSocketConnect,
    onDisconnect: handleWebSocketDisconnect,
  });

  // Create conversation mutation
  const createConversationMutation = useMutation({
    mutationFn: createConversation,
    onSuccess: (conversation) => {
      setActiveConversation(conversation);
      queryClient.invalidateQueries({ queryKey: ['conversations'] });
    },
  });

  // Send message mutation
  const sendMessageMutation = useMutation({
    mutationFn: sendMessage,
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ['messages', activeConversation?.id] });
    },
  });

  // Initialize user
  useEffect(() => {
    const initUser = async () => {
      try {
        // Try to get existing demo user
        let user;
        try {
          user = await getUserByUsername('demo_user');
        } catch {
          // Create demo user if doesn't exist
          user = await createUser('demo_user', 'demo@example.com');
        }
        setCurrentUser(user);
        setIsInitialized(true);
      } catch (error) {
        console.error('Error initializing user:', error);
      }
    };

    if (!isInitialized) {
      initUser();
    }
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [isInitialized]); // setCurrentUser is stable from Zustand

  const handleSelectAgent = (agent: Agent) => {
    setSelectedAgent(agent);
  };

  const handleCreateConversation = () => {
    if (!currentUser || !selectedAgent) return;
    // Open modal to customize system prompt
    setShowSystemPromptModal(true);
  };

  const handleConfirmSystemPrompt = (systemPrompt: string) => {
    if (!currentUser || !selectedAgent) return;

    createConversationMutation.mutate({
      title: `Chat with ${selectedAgent.name}`,
      conversation_type: 'human_agent',
      system_prompt: systemPrompt || undefined,
      participants: [
        { type: 'user', id: currentUser.id },
        { type: 'agent', id: selectedAgent.id },
      ],
    });
    
    setShowSystemPromptModal(false);
  };

  const handleSelectConversation = (conversation: Conversation) => {
    setActiveTab('1-on-1');
    setActiveConversation(conversation);
    setActiveTeamChat(null);
  };

  const handleSendMessage = async (content: string) => {
    if (!activeConversation || !currentUser) return;

    try {
      await sendMessageMutation.mutateAsync({
        conversation_id: activeConversation.id,
        content,
        sender_type: 'user',
        sender_id: currentUser.id,
        stream: true, // Enable streaming
      });
    } catch (error) {
      console.error('Error sending message:', error);
    }
  };

  // Team Chat handlers
  const handleCreateTeamChat = () => {
    setShowTeamChatModal(true);
  };

  const handleConfirmTeamChat = async (title: string, agentIds: string[]) => {
    if (!currentUser) return;

    try {
      const result = await createTeamChat({
        title,
        agent_ids: agentIds,
        user_id: currentUser.id,
      });

      setShowTeamChatModal(false);
      
      // Switch to team tab and the new team chat
      setActiveTab('team');
      setActiveTeamChat(result.conversation);
      setTeamChatParticipants(result.participants);
      setTeamChatMessages([]);
      
      // Close regular conversation
      setActiveConversation(null);
      
      // Refresh team chats list
      queryClient.invalidateQueries({ queryKey: ['teamChats'] });
    } catch (error) {
      console.error('Error creating team chat:', error);
    }
  };

  const handleSelectTeamChat = async (teamChat: any) => {
    setActiveTab('team');
    setActiveTeamChat(teamChat);
    setActiveConversation(null);
    
    try {
      // Load messages and participants
      const [messagesData, participantsData] = await Promise.all([
        getTeamMessages(teamChat.id),
        getTeamParticipants(teamChat.id),
      ]);
      
      setTeamChatMessages(messagesData.messages || []);
      setTeamChatParticipants(participantsData);
    } catch (error) {
      console.error('Error loading team chat:', error);
    }
  };

  const handleSendTeamMessage = async (content: string) => {
    if (!activeTeamChat || !currentUser) return;

    // Extract mentions from content to show working agents immediately
    const mentionMatches = content.match(/@([\w\-]+)/g);
    const mentions = mentionMatches ? mentionMatches.map(m => m.substring(1)) : [];
    
    // Add user message optimistically (show immediately)
    const tempId = `temp-${Date.now()}`;
    const optimisticMessage = {
      id: tempId,
      content: content,
      sender: {
        type: 'user' as const,
        name: currentUser.username,
        id: currentUser.id,
      },
      created_at: new Date().toISOString(),
    };
    setTeamChatMessages(prev => [...prev, optimisticMessage]);

    // Determine which agents will respond based on mentions
    let mentionedAgents: Array<{id: string, name: string}> = [];
    if (mentions.length > 0) {
      const lowerMentions = mentions.map(m => m.toLowerCase());
      
      if (lowerMentions.includes('everyone')) {
        // All agents will respond
        mentionedAgents = teamChatParticipants?.agents.map((a: any) => ({
          id: a.id,
          name: a.name
        })) || [];
      } else {
        // Find matching agents
        mentionedAgents = teamChatParticipants?.agents
          .filter((a: any) => 
            lowerMentions.some(mention => 
              a.name.toLowerCase().includes(mention) || 
              mention.includes(a.name.toLowerCase())
            )
          )
          .map((a: any) => ({ id: a.id, name: a.name })) || [];
      }
    }

    // Show working agents indicator if any agents were mentioned
    if (mentionedAgents.length > 0) {
      setWorkingAgents(mentionedAgents);
      setIsSendingTeamMessage(true);
    }
    
    try {
      const result = await sendTeamMessage(activeTeamChat.id, {
        content,
        user_id: currentUser.id,
      });

      // Update the optimistic message with the real one
      if (result.user_message) {
        setTeamChatMessages(prev => 
          prev.map(msg => 
            msg.id === tempId 
              ? {
                  id: result.user_message.id,
                  content: result.user_message.content,
                  sender: {
                    type: 'user' as const,
                    name: currentUser.username,
                    id: currentUser.id,
                  },
                  created_at: result.user_message.created_at,
                }
              : msg
          )
        );
      }

      // Add agent responses
      if (result.agent_responses) {
        for (const agentResp of result.agent_responses) {
          // Find agent info
          const agent = teamChatParticipants?.agents.find((a: any) => a.id === agentResp.sender_id);
          
          setTeamChatMessages(prev => [...prev, {
            id: agentResp.id,
            content: agentResp.content,
            sender: {
              type: 'agent',
              name: agent?.name || 'Agent',
              id: agentResp.sender_id,
              model: agent?.model,
            },
            created_at: agentResp.created_at,
          }]);
        }
      }
      
      // Set acknowledgments (agents who saw but didn't respond)
      if (result.acknowledgments && result.acknowledgments.length > 0) {
        setAcknowledgments(result.acknowledgments);
        // Clear acknowledgments after a few seconds
        setTimeout(() => setAcknowledgments([]), 5000);
      }
    } catch (error) {
      console.error('Error sending team message:', error);
      // Remove the optimistic message on error
      setTeamChatMessages(prev => prev.filter(msg => msg.id !== tempId));
    } finally {
      setIsSendingTeamMessage(false);
      setWorkingAgents([]); // Clear working agents when done
    }
  };

  if (!isInitialized) {
    return (
      <div className="h-screen flex items-center justify-center">
        <div className="text-center">
          <div className="animate-spin rounded-full h-12 w-12 border-b-2 border-primary-500 mx-auto mb-4"></div>
          <p className="text-gray-600">Initializing...</p>
        </div>
      </div>
    );
  }

  return (
    <div className="h-screen flex overflow-hidden">
      {/* Sidebar */}
      <Sidebar
        agents={agents}
        currentUser={currentUser}
        selectedAgent={selectedAgent}
        onSelectAgent={handleSelectAgent}
        onCreateConversation={handleCreateConversation}
        onCreateTeamChat={handleCreateTeamChat}
        onCreateAgent={() => setShowCreateAgentModal(true)}
      />

      {/* Conversation List */}
      <div className="w-80 border-r border-gray-200 bg-white">
        <div className="h-full flex flex-col">
          {/* Tabs */}
          <div className="flex border-b border-gray-200 bg-white">
            <button
              onClick={() => {
                setActiveTab('1-on-1');
                setActiveTeamChat(null);
                setActiveConversation(null);
              }}
              className={`flex-1 px-4 py-3 text-sm font-medium ${
                activeTab === '1-on-1'
                  ? 'text-gray-900 border-b-2 border-primary-500'
                  : 'text-gray-500 hover:text-gray-700'
              }`}
            >
              1-on-1 Chats
            </button>
            <button
              onClick={() => {
                setActiveTab('team');
                setActiveConversation(null);
                setActiveTeamChat(null);
              }}
              className={`flex-1 px-4 py-3 text-sm font-medium ${
                activeTab === 'team'
                  ? 'text-gray-900 border-b-2 border-primary-500'
                  : 'text-gray-500 hover:text-gray-700'
              }`}
            >
              Team Chats
            </button>
          </div>

          {/* List */}
          <div className="flex-1 overflow-y-auto scrollbar-thin">
            {activeTab === '1-on-1' ? (
              <ConversationList
                conversations={conversations.filter((c: any) => c.conversation_type === 'human_agent')}
                activeConversationId={activeConversation?.id}
                onSelectConversation={handleSelectConversation}
              />
            ) : (
              <>
                <div className="p-4 border-b border-gray-200 bg-white">
                  <h2 className="text-lg font-semibold text-gray-900">Team Chats</h2>
                </div>
                {teamChats.length === 0 ? (
                  <div className="p-4 text-center text-gray-500">
                    <p>No team chats yet</p>
                  </div>
                ) : (
                  <div className="divide-y divide-gray-200">
                    {teamChats.map((chat: any) => (
                      <button
                        key={chat.id}
                        onClick={() => handleSelectTeamChat(chat)}
                        className={`w-full p-4 text-left hover:bg-gray-50 transition-colors ${
                          activeTeamChat?.id === chat.id
                            ? 'bg-primary-50 border-l-4 border-primary-500'
                            : ''
                        }`}
                      >
                        <div className="flex items-start gap-3">
                          <div className="text-2xl">👥</div>
                          <div className="flex-1 min-w-0">
                            <div className="flex items-center justify-between mb-1">
                              <h3 className="font-medium text-gray-900 truncate">
                                {chat.title}
                              </h3>
                            </div>
                            <p className="text-sm text-gray-500">
                              {chat.participants.agents.length} agent{chat.participants.agents.length !== 1 ? 's' : ''}
                            </p>
                          </div>
                        </div>
                      </button>
                    ))}
                  </div>
                )}
              </>
            )}
          </div>
        </div>
      </div>

      {/* Main Chat Area */}
      {activeTeamChat ? (
        <TeamChatWindow
          conversationId={activeTeamChat.id}
          conversationTitle={activeTeamChat.title}
          messages={teamChatMessages}
          participants={teamChatParticipants || { user: null, agents: [] }}
          onSendMessage={handleSendTeamMessage}
          isSending={isSendingTeamMessage}
          workingAgents={workingAgents}
          acknowledgments={acknowledgments}
        />
      ) : (
        <ChatWindow
          messages={messages}
          onSendMessage={handleSendMessage}
          isTyping={isTyping}
          streamingMessage={streamingMessage}
          notice={notice || undefined}
        />
      )}

      {/* Modals */}
      <SystemPromptModal
        isOpen={showSystemPromptModal}
        agent={selectedAgent}
        onConfirm={handleConfirmSystemPrompt}
        onCancel={() => setShowSystemPromptModal(false)}
      />

      <CreateTeamChatModal
        isOpen={showTeamChatModal}
        agents={agents}
        onConfirm={handleConfirmTeamChat}
        onCancel={() => setShowTeamChatModal(false)}
      />

      <CreateAgentModal
        isOpen={showCreateAgentModal}
        onClose={() => setShowCreateAgentModal(false)}
      />
    </div>
  );
}

export default App;
