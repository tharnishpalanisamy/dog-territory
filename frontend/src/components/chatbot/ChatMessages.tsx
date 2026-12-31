import { useEffect, useRef } from "react";
import { PawPrint } from "lucide-react";
import type { ChatMessage as Message } from "../../types/chat";
import ChatMessage from "./ChatMessage";
import SuggestedPrompts from "./SuggestedPrompts";
import TypingIndicator from "./TypingIndicator";

export default function ChatMessages({ messages, isLoading, isTyping = false, onSelect, onRetry }: { messages: Message[]; isLoading: boolean; isTyping?: boolean; onSelect: (text: string) => void; onRetry: (text: string, id: string) => void }) {
  const endRef = useRef<HTMLDivElement>(null);
  useEffect(() => {
    endRef.current?.scrollIntoView({ behavior: "smooth", block: "end" });
  }, [messages, isLoading, isTyping]);
  return <div className="dt-chat-messages" aria-live="polite">
    {!messages.length && <div className="dt-chat-welcome"><div className="dt-chat-welcome-mark"><PawPrint size={22} strokeWidth={2} /></div><h2>Here for your community</h2><p>Get help caring for dogs in your neighborhood.</p><SuggestedPrompts onSelect={onSelect} /></div>}
    {messages.map((message) => <ChatMessage key={message.id} message={message} onRetry={onRetry} />)}
    {(isLoading || isTyping) && <div className="dt-chat-row assistant"><TypingIndicator /></div>}
    <div ref={endRef} />
  </div>;
}
