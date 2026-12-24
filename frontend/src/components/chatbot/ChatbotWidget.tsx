import { useEffect, useRef, useState } from "react";
import { useChat } from "../../hooks/useChat";
import ChatWindow from "./ChatWindow";
import ChatbotToggle from "./ChatbotToggle";
import "./chatbot.css";

export default function ChatbotWidget() {
  const [open, setOpen] = useState(false);
  const toggleRef = useRef<HTMLButtonElement>(null);
  const { messages, isLoading, sendMessage, reset } = useChat();
  useEffect(() => { if (!open) return; const onKey = (event: KeyboardEvent) => { if (event.key === "Escape") { setOpen(false); toggleRef.current?.focus(); } }; document.addEventListener("keydown", onKey); return () => document.removeEventListener("keydown", onKey); }, [open]);
  return <div className="dt-chat-widget">{open && <ChatWindow messages={messages} isLoading={isLoading} onClose={() => { setOpen(false); toggleRef.current?.focus(); }} onReset={reset} onSend={(text) => void sendMessage(text)} onRetry={(text, id) => void sendMessage(text, id)} />}<ChatbotToggle buttonRef={toggleRef} open={open} onClick={() => setOpen((value) => !value)} />
  </div>;
}
