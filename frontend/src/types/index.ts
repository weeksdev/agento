export interface User {
  id: string;
  username: string;
  email: string;
  created_at: string;
  updated_at: string;
}

export interface Agent {
  id: string;
  name: string;
  model: string;
  system_prompt?: string;
  metadata?: Record<string, any>;
  created_at: string;
  updated_at: string;
}

export interface Message {
  id: string;
  conversation_id: string;
  sender_type: 'user' | 'agent' | 'system';
  sender_id?: string;
  role: 'user' | 'assistant' | 'system' | 'function' | 'tool';
  content: string;
  metadata?: Record<string, any>;
  created_at: string;
}

export interface Conversation {
  id: string;
  title?: string;
  conversation_type: 'human_agent' | 'agent_agent' | 'multi_party';
  system_prompt?: string;
  created_at: string;
  updated_at: string;
}

export interface ParticipantInfo {
  type: 'user' | 'agent';
  id: string;
}

export interface CreateConversationRequest {
  title?: string;
  conversation_type?: 'human_agent' | 'agent_agent' | 'multi_party';
  system_prompt?: string;
  participants: ParticipantInfo[];
}

export interface ChatRequest {
  conversation_id: string;
  content: string;
  sender_type: 'user' | 'agent';
  sender_id: string;
  stream?: boolean;
}

export interface WSMessage {
  type: 'message' | 'typing' | 'stream' | 'ack' | 'notice' | 'agent_working' | 'agent_opt_in' | 'agent_opt_out' | 'agent_using_tool' | 'agent_tool_complete';
  message_id?: string;
  sender_type?: string;
  sender_id?: string;
  sender_name?: string;
  content?: string;
  created_at?: string;
  role?: string;
  is_complete?: boolean;
  token?: string;
  is_typing?: boolean;
  status?: string;
  notice_type?: string;
  agent_name?: string;
  agent_id?: string;
  turn?: number;
}
