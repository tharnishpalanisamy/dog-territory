import api from "../lib/api";
import type { Conversation, ConversationMessage, ConversationSendResponse } from "../types/chat";

export const chatService = {
  async createConversation(firstMessage: string): Promise<Conversation> {
    // The backend applies its title utility to this seed text before saving.
    const { data } = await api.post<Conversation>("/conversations/", { title: firstMessage });
    return data;
  },
  async getConversations(): Promise<Conversation[]> {
    const { data } = await api.get<Conversation[]>("/conversations/", { params: { skip: 0, limit: 100 } });
    return data;
  },
  async getMessages(conversationId: string): Promise<ConversationMessage[]> {
    const { data } = await api.get<ConversationMessage[]>(`/conversations/${conversationId}/messages`, { params: { skip: 0, limit: 100, order: "asc" } });
    return data;
  },
  async sendConversationMessage(conversationId: string, content: string): Promise<ConversationSendResponse> {
    const { data } = await api.post<ConversationSendResponse>(`/conversations/${conversationId}/chat`, { content });
    return data;
  },
  async deleteConversation(conversationId: string): Promise<void> {
    await api.delete(`/conversations/${conversationId}`);
  },
  async renameConversation(conversationId: string, title: string): Promise<Conversation> {
    const { data } = await api.patch<Conversation>(`/conversations/${conversationId}`, { title });
    return data;
  },
};
