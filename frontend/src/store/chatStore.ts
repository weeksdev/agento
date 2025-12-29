import { create } from 'zustand';
import type { User, Agent, Conversation, Message } from '../types';

interface ChatState {
  currentUser: User | null;
  selectedAgent: Agent | null;
  activeConversation: Conversation | null;
  messages: Message[];
  streamingMessage: string;
  isTyping: boolean;
  notice: string | null;
  
  setCurrentUser: (user: User | null) => void;
  setSelectedAgent: (agent: Agent | null) => void;
  setActiveConversation: (conversation: Conversation | null) => void;
  setMessages: (messages: Message[]) => void;
  addMessage: (message: Message) => void;
  appendStreamingToken: (token: string) => void;
  completeStreamingMessage: () => void;
  setIsTyping: (isTyping: boolean) => void;
  setNotice: (notice: string | null) => void;
  clearMessages: () => void;
}

export const useChatStore = create<ChatState>((set) => ({
  currentUser: null,
  selectedAgent: null,
  activeConversation: null,
  messages: [],
  streamingMessage: '',
  isTyping: false,
  notice: null,

  setCurrentUser: (user) => set({ currentUser: user }),
  
  setSelectedAgent: (agent) => set({ selectedAgent: agent }),
  
  setActiveConversation: (conversation) =>
    set({ activeConversation: conversation, messages: [], streamingMessage: '', notice: null }),
  
  setMessages: (messages) => set({ messages }),
  
  addMessage: (message) =>
    set((state) => {
      // Check if message already exists to prevent duplicates
      const messageExists = state.messages.some((m) => m.id === message.id);
      if (messageExists) {
        return state; // Don't update if message already exists
      }
      return {
        messages: [...state.messages, message],
      };
    }),
  
  appendStreamingToken: (token) =>
    set((state) => ({
      streamingMessage: state.streamingMessage + token,
    })),
  
  completeStreamingMessage: () =>
    set({ streamingMessage: '' }),
  
  setIsTyping: (isTyping) => set({ isTyping }),

  setNotice: (notice) => set({ notice }),
  
  clearMessages: () => set({ messages: [], streamingMessage: '', notice: null }),
}));

