import { useEffect, useRef } from "react";
import type { ChatMessage as Message } from "../../types/chat";
import ChatMessage from "./ChatMessage";
import SuggestedPrompts from "./SuggestedPrompts";
import TypingIndicator from "./TypingIndicator";

export default function ChatMessages({ messages, isLoading, onSelect, onRetry }: { messages: Message[]; isLoading: boolean; onSelect: (text: string) => void; onRetry: (text: string, id: string) => void }) {
  const endRef = useRef<HTMLDivElement>(null);
  useEffect(() => {
    endRef.current?.scrollIntoView({ behavior: "smooth", block: "end" });
  }, [messages, isLoading]);
  return <div className="dt-chat-messages" aria-live="polite">
    {!messages.length && <div className="dt-chat-welcome"><div className="dt-chat-welcome-mark">✦</div><h2>Hello! I'm your Dog Territory assistant.</h2><p>How can I help you today?</p><SuggestedPrompts onSelect={onSelect} /></div>}
    {messages.map((message) => <ChatMessage key={message.id} message={message} onRetry={onRetry} />)}
    {isLoading && <div className="dt-chat-row assistant"><TypingIndicator /></div>}
    <div ref={endRef} />
  </div>;
}
