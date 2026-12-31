import { useState } from "react";
import { RotateCcw } from "lucide-react";
import type { ChatMessage as Message } from "../../types/chat";

export default function ChatMessage({ message, onRetry }: { message: Message; onRetry: (text: string, id: string) => void }) {
  const [showSources, setShowSources] = useState(false);

  return <article className={`dt-chat-row ${message.role}`}>
    <div className={`dt-chat-bubble ${message.error ? "error" : ""}`}>
      <p>{message.content}</p>
      {message.error && message.retryText && <button className="dt-chat-retry" onClick={() => onRetry(message.retryText!, message.id)}><RotateCcw size={13} /> Try again</button>}
      {!!message.sources?.length && <section className="dt-chat-sources" aria-label="Answer sources">
        <button onClick={() => setShowSources((value) => !value)} aria-expanded={showSources}>
          Sources <span className="dt-chat-source-count">{message.sources.length}</span>
          <span className="dt-chat-sources-toggle" aria-hidden="true">{showSources ? "−" : "+"}</span>
        </button>
        {showSources && <ul>{message.sources.map((source, index) => <li key={`${source.document}-${index}`}>
          <strong title={source.document}>{source.document}</strong>
          <span title={source.category}>{source.category.replace(/_/g, " ")}</span>
        </li>)}</ul>}
      </section>}
    </div>
  </article>;
}
