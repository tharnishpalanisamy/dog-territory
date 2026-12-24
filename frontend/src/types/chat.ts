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
