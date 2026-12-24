import { useState } from "react";
import { RotateCcw } from "lucide-react";
import type { ChatMessage as Message } from "../../types/chat";

export default function ChatMessage({ message, onRetry }: { message: Message; onRetry: (text: string, id: string) => void }) {
  const [showSources, setShowSources] = useState(false);
  return <article className={`dt-chat-row ${message.role}`}>
    <div className={`dt-chat-bubble ${message.error ? "error" : ""}`}>
      <p>{message.content}</p>
      {message.error && message.retryText && <button className="dt-chat-retry" onClick={() => onRetry(message.retryText!, message.id)}><RotateCcw size={13} /> Try again</button>}
      {!!message.sources?.length && <div className="dt-chat-sources"><button onClick={() => setShowSources((value) => !value)} aria-expanded={showSources}>Sources ({message.sources.length}) <span>{showSources ? "−" : "+"}</span></button>{showSources && message.sources.map((source, index) => <div key={`${source.document}-${index}`}><strong>{source.document}</strong><span>{source.category}</span></div>)}</div>}
    </div>
  </article>;
}
