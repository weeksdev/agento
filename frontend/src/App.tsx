import { useEffect, useState, useCallback, useRef } from 'react';
import { useQuery, useMutation, useQueryClient } from '@tanstack/react-query';
import { Sidebar } from './components/Sidebar';
import { ChatWindow } from './components/ChatWindow';
import { ConversationList } from './components/ConversationList';
import { SystemPromptModal } from './components/SystemPromptModal';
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
    setCurrentUser,
    setSelectedAgent,
    setActiveConversation,
    setMessages,
    addMessage,
    appendStreamingToken,
    completeStreamingMessage,
    setIsTyping,
  } = useChatStore();

  const [isInitialized, setIsInitialized] = useState(false);
  const [showSystemPromptModal, setShowSystemPromptModal] = useState(false);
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
      }
    },
    [
      activeConversation,
      addMessage,
      appendStreamingToken,
      completeStreamingMessage,
      setIsTyping,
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
    setActiveConversation(conversation);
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
      />

      {/* Conversation List */}
      <div className="w-80 border-r border-gray-200 bg-white">
        <ConversationList
          conversations={conversations}
          activeConversationId={activeConversation?.id}
          onSelectConversation={handleSelectConversation}
        />
      </div>

      {/* Main Chat Area */}
      <ChatWindow
        messages={messages}
        onSendMessage={handleSendMessage}
        isTyping={isTyping}
        streamingMessage={streamingMessage}
      />

      {/* System Prompt Modal */}
      <SystemPromptModal
        isOpen={showSystemPromptModal}
        agent={selectedAgent}
        onConfirm={handleConfirmSystemPrompt}
        onCancel={() => setShowSystemPromptModal(false)}
      />
    </div>
  );
}

export default App;

