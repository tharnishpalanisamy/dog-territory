import api from "../lib/api";
import type { ChatRequest, ChatResponse } from "../types/chat";

export const chatService = {
  async sendMessage(message: string): Promise<ChatResponse> {
    const { data } = await api.post<ChatResponse>("/chat/", { message } satisfies ChatRequest);
    return data;
  },
};
