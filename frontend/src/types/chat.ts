export interface ChatSource {
  document: string;
  category: string;
}

export interface ChatRequest {
  message: string;
}

export interface ChatResponse {
  response: string;
  model: string;
  sources: ChatSource[];
}

export type ChatRole = "user" | "assistant";

export interface ChatMessage {
  id: string;
  role: ChatRole;
  content: string;
  timestamp: Date;
  sources?: ChatSource[];
  error?: boolean;
  retryText?: string;
}

export interface Conversation {
  id: string;
  title: string;
  created_at: string;
  updated_at: string;
}

export interface ConversationMessage {
  id: string;
  role: ChatRole;
  content: string;
  created_at: string;
}

export interface ConversationSendResponse {
  conversation_id: string;
  user_message: ConversationMessage;
  assistant_message: ConversationMessage;
}
