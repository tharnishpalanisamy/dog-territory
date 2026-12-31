import { useCallback, useEffect, useRef, useState } from "react";
import axios from "axios";
import { chatService } from "../services/chatService";
import type { ChatMessage, Conversation } from "../types/chat";
import { createMessageId, getChatErrorMessage } from "../utils/chatHelpers";

function toChatMessage(message: { id: string; role: "user" | "assistant"; content: string; created_at: string; sources?: ChatMessage["sources"] }): ChatMessage {
  return { id: message.id, role: message.role, content: message.content, timestamp: new Date(message.created_at), sources: message.sources };
}

function getHistoryErrorMessage(error: unknown): string {
  if (!axios.isAxiosError(error)) return "Could not load conversation history. Please try again.";
  if (!error.response) return "Could not reach the conversation history service. Check your connection and try again.";
  if (error.response.status === 401 || error.response.status === 403) return "Sign in again to view your conversation history.";
  const detail = error.response.data?.detail;
  return typeof detail === "string" ? detail : "Could not load conversation history. Please try again.";
}

export function useChat() {
  const [messages, setMessages] = useState<ChatMessage[]>([]);
  const [conversations, setConversations] = useState<Conversation[]>([]);
  const [activeConversationId, setActiveConversationId] = useState<string | null>(null);
  const [isLoading, setIsLoading] = useState(false);
  const [isSending, setIsSending] = useState(false);
  const [historyError, setHistoryError] = useState<string | null>(null);
  const pending = useRef(false);
  const activeIdRef = useRef<string | null>(null);
  const requestVersion = useRef(0);
  const historyLoaded = useRef(false);
  const setActive = useCallback((id: string | null) => { activeIdRef.current = id; setActiveConversationId(id); }, []);

  const refreshConversations = useCallback(async () => {
    setIsLoading(true);
    setHistoryError(null);
    try {
      const items = await chatService.getConversations();
      setConversations(items);
      historyLoaded.current = true;
    } catch (error) {
      setHistoryError(getHistoryErrorMessage(error));
    } finally { setIsLoading(false); }
  }, []);

  useEffect(() => { void refreshConversations(); }, [refreshConversations]);

  const sendMessage = useCallback(async (rawText: string, retryId?: string) => {
    const text = rawText.trim().slice(0, 4000);
    if (!text || pending.current) return;
    pending.current = true;
    setIsSending(true);
    const version = requestVersion.current;
    const conversationAtStart = activeIdRef.current;
    let userMessageId = retryId;
    if (!retryId) {
      userMessageId = createMessageId();
      setMessages((current) => [...current, {
        id: userMessageId!,
        role: "user",
        content: text,
        timestamp: new Date(),
      }]);
    }
    if (retryId) setMessages((current) => current.filter((message) => message.id !== retryId));
    try {
      let conversationId = conversationAtStart;
      if (!conversationId) {
        const created = await chatService.createConversation(text);
        conversationId = created.id;
        // Keep the ID immediately: if chat fails, retrying sends to this conversation.
        if (requestVersion.current !== version || activeIdRef.current !== null) return;
        setActive(conversationId);
      }
      const response = await chatService.sendConversationMessage(conversationId, text);
      if (requestVersion.current !== version || activeIdRef.current !== conversationId) return;
      setMessages((current) => [
        ...current.map((message) => message.id === userMessageId ? toChatMessage(response.user_message) : message),
        toChatMessage(response.assistant_message),
      ]);
      setConversations((current) => {
        const found = current.find((item) => item.id === conversationId);
        const updated = found ? { ...found, updated_at: response.assistant_message.created_at } : { id: conversationId!, title: text, created_at: response.user_message.created_at, updated_at: response.assistant_message.created_at };
        return [updated, ...current.filter((item) => item.id !== conversationId)];
      });
    } catch (error) {
      if (requestVersion.current === version) setMessages((current) => [...current, { id: createMessageId(), role: "assistant", content: getChatErrorMessage(error), timestamp: new Date(), error: true, retryText: text }]);
    } finally {
      pending.current = false;
      setIsSending(false);
      if (historyLoaded.current) void refreshConversations();
    }
  }, [refreshConversations, setActive]);

  const selectConversation = useCallback(async (id: string) => {
    const version = ++requestVersion.current;
    setActive(id);
    setMessages([]);
    setIsLoading(true);
    try {
      const history = await chatService.getMessages(id);
      if (requestVersion.current === version && activeIdRef.current === id) setMessages(history.map(toChatMessage));
    } catch (error) {
      if (requestVersion.current === version) setHistoryError(getHistoryErrorMessage(error));
    } finally { if (requestVersion.current === version) setIsLoading(false); }
  }, [setActive]);

  const reset = useCallback(() => {
    requestVersion.current += 1;
    setActive(null);
    setMessages([]);
    setHistoryError(null);
  }, [setActive]);

  const deleteConversation = useCallback(async (id: string) => {
    await chatService.deleteConversation(id);
    setConversations((current) => current.filter((item) => item.id !== id));
    if (activeIdRef.current === id) reset();
  }, [reset]);

  const renameConversation = useCallback(async (id: string, title: string) => {
    const updated = await chatService.renameConversation(id, title);
    setConversations((current) => current.map((item) => item.id === id ? updated : item));
  }, []);

  return { messages, conversations, activeConversationId, isLoading, isSending, historyError, sendMessage, reset, refreshConversations, selectConversation, deleteConversation, renameConversation };
}
