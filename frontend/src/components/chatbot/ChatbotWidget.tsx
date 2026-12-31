import { useEffect, useRef, useState } from "react";
import { useChat } from "../../hooks/useChat";
import { useAuth } from "../../hooks/useAuth";
import ChatWindow from "./ChatWindow";
import ChatbotToggle from "./ChatbotToggle";
import "./chatbot.css";

export default function ChatbotWidget() {
  const [open, setOpen] = useState(false);
  const [hasNotification, setHasNotification] = useState(false);
  const toggleRef = useRef<HTMLButtonElement>(null);
  const { messages, conversations, activeConversationId, isLoading, isSending, historyError, sendMessage, reset, refreshConversations, selectConversation, deleteConversation, renameConversation } = useChat();
  const { user } = useAuth();
  const lastAssistantMessageId = useRef<string | null>(null);
  const currentMessages = useRef(messages);
  currentMessages.current = messages;
  const userId = user?.id ?? null;
  useEffect(() => {
    setHasNotification(userId !== null);
    lastAssistantMessageId.current = [...currentMessages.current].reverse().find((message) => message.role === "assistant" && !message.error)?.id ?? null;
  }, [userId]);
  useEffect(() => {
    const latestAssistant = [...messages].reverse().find((message) => message.role === "assistant" && !message.error);
    if (!latestAssistant || latestAssistant.id === lastAssistantMessageId.current) return;
    lastAssistantMessageId.current = latestAssistant.id;
    if (!open) setHasNotification(true);
  }, [messages, open]);
  useEffect(() => { if (!open) return; const onKey = (event: KeyboardEvent) => { if (event.key === "Escape") { setOpen(false); toggleRef.current?.focus(); } }; document.addEventListener("keydown", onKey); return () => document.removeEventListener("keydown", onKey); }, [open]);
  return <div className="dt-chat-widget">{open && <ChatWindow messages={messages} conversations={conversations} activeConversationId={activeConversationId} isLoading={isLoading} isSending={isSending} historyError={historyError} onClose={() => { setOpen(false); toggleRef.current?.focus(); }} onReset={reset} onHistoryRefresh={() => void refreshConversations()} onSelectConversation={(id) => void selectConversation(id)} onDeleteConversation={deleteConversation} onRenameConversation={renameConversation} onSend={(text) => void sendMessage(text)} onRetry={(text, id) => void sendMessage(text, id)} />}<ChatbotToggle buttonRef={toggleRef} open={open} hasNotification={hasNotification} onClick={() => { if (!open) setHasNotification(false); setOpen((value) => !value); }} />
  </div>;
}
