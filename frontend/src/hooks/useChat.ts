import { useCallback, useRef, useState } from "react";
import { chatService } from "../services/chatService";
import type { ChatMessage } from "../types/chat";
import { createMessageId, getChatErrorMessage } from "../utils/chatHelpers";

export function useChat() {
  const [messages, setMessages] = useState<ChatMessage[]>([]);
  const [isLoading, setIsLoading] = useState(false);
  const pending = useRef(false);

  const sendMessage = useCallback(async (rawText: string, retryId?: string) => {
    const text = rawText.trim().slice(0, 4000);
    if (!text || pending.current) return;
    pending.current = true;
    setIsLoading(true);
    let userId = retryId;
    if (retryId) {
      // Remove the failed assistant response immediately. Keeping it with
      // `error: false` leaves the stale failure text visible during retry.
      setMessages((current) => current.filter((message) => message.id !== retryId));
    } else {
      userId = createMessageId();
      setMessages((current) => [...current, { id: userId!, role: "user", content: text, timestamp: new Date() }]);
    }
    try {
      const response = await chatService.sendMessage(text);
      setMessages((current) => [...current, {
        id: createMessageId(), role: "assistant", content: response.response, timestamp: new Date(), sources: response.sources ?? [],
      }]);
    } catch (error) {
      const detail = getChatErrorMessage(error);
      setMessages((current) => [...current, { id: createMessageId(), role: "assistant", content: detail, timestamp: new Date(), error: true, retryText: text }]);
    } finally {
      pending.current = false;
      setIsLoading(false);
    }
  }, []);

  const reset = useCallback(() => { if (!pending.current) setMessages([]); }, []);
  return { messages, isLoading, sendMessage, reset };
}
