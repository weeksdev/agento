import { create } from 'zustand';
import type { User, Agent, Conversation, Message } from '../types';

interface ChatState {
  currentUser: User | null;
  selectedAgent: Agent | null;
  activeConversation: Conversation | null;
  messages: Message[];
  streamingMessage: string;
  isTyping: boolean;
  
  setCurrentUser: (user: User | null) => void;
  setSelectedAgent: (agent: Agent | null) => void;
  setActiveConversation: (conversation: Conversation | null) => void;
  setMessages: (messages: Message[]) => void;
  addMessage: (message: Message) => void;
  appendStreamingToken: (token: string) => void;
  completeStreamingMessage: () => void;
  setIsTyping: (isTyping: boolean) => void;
  clearMessages: () => void;
}

export const useChatStore = create<ChatState>((set) => ({
  currentUser: null,
  selectedAgent: null,
  activeConversation: null,
  messages: [],
  streamingMessage: '',
  isTyping: false,

  setCurrentUser: (user) => set({ currentUser: user }),
  
  setSelectedAgent: (agent) => set({ selectedAgent: agent }),
  
  setActiveConversation: (conversation) =>
    set({ activeConversation: conversation, messages: [], streamingMessage: '' }),
  
  setMessages: (messages) => set({ messages }),
  
  addMessage: (message) =>
    set((state) => ({
      messages: [...state.messages, message],
    })),
  
  appendStreamingToken: (token) =>
    set((state) => ({
      streamingMessage: state.streamingMessage + token,
    })),
  
  completeStreamingMessage: () =>
    set({ streamingMessage: '' }),
  
  setIsTyping: (isTyping) => set({ isTyping }),
  
  clearMessages: () => set({ messages: [], streamingMessage: '' }),
}));

