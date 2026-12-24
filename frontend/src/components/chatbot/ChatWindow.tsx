import ChatHeader from "./ChatHeader";
import ChatInput from "./ChatInput";
import ChatMessages from "./ChatMessages";
import type { ChatMessage } from "../../types/chat";

export default function ChatWindow({ messages, isLoading, onClose, onReset, onSend, onRetry }: { messages: ChatMessage[]; isLoading: boolean; onClose: () => void; onReset: () => void; onSend: (text: string) => void; onRetry: (text: string, id: string) => void }) {
  return <section className="dt-chat-window" aria-label="Dog Territory AI chat"><ChatHeader onClose={onClose} onReset={onReset} /><ChatMessages messages={messages} isLoading={isLoading} onSelect={onSend} onRetry={onRetry} /><ChatInput disabled={isLoading} onSend={onSend} /></section>;
}
