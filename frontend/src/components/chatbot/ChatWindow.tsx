import ChatHeader from "./ChatHeader";
import ChatInput from "./ChatInput";
import ChatMessages from "./ChatMessages";
import type { ChatMessage } from "../../types/chat";
import type { Conversation } from "../../types/chat";
import { Clock3, MessageSquarePlus, Trash2 } from "lucide-react";
import { useState } from "react";

export default function ChatWindow({ messages, conversations, activeConversationId, isLoading, isSending, historyError, onClose, onReset, onHistoryRefresh, onSelectConversation, onDeleteConversation, onSend, onRetry }: { messages: ChatMessage[]; conversations: Conversation[]; activeConversationId: string | null; isLoading: boolean; isSending: boolean; historyError: string | null; onClose: () => void; onReset: () => void; onHistoryRefresh: () => void; onSelectConversation: (id: string) => void; onDeleteConversation: (id: string) => Promise<void>; onSend: (text: string) => void; onRetry: (text: string, id: string) => void }) {
  const [showHistory, setShowHistory] = useState(false);
  const [deleteError, setDeleteError] = useState<string | null>(null);
  const openHistory = () => { setShowHistory((value) => !value); onHistoryRefresh(); };
  const deleteItem = async (item: Conversation) => {
    if (!window.confirm(`Delete “${item.title}”? This cannot be undone.`)) return;
    setDeleteError(null);
    try { await onDeleteConversation(item.id); } catch { setDeleteError("Could not delete this conversation. Please try again."); }
  };
  return <section className="dt-chat-window" aria-label="Dog Territory AI chat"><ChatHeader onClose={onClose} onReset={() => { setShowHistory(false); onReset(); }} onHistory={openHistory} />
    {showHistory ? <aside className="dt-chat-history" aria-label="Conversation history"><div className="dt-chat-history-head"><strong><Clock3 size={15} /> Recent conversations</strong><button className="dt-chat-icon-button" onClick={() => { setShowHistory(false); onReset(); }} aria-label="New chat"><MessageSquarePlus size={16} /></button></div>{historyError && <p className="dt-chat-history-error">{historyError}</p>}{deleteError && <p className="dt-chat-history-error">{deleteError}</p>}{isLoading && !conversations.length ? <p className="dt-chat-history-empty">Loading conversations…</p> : conversations.length ? <ul>{conversations.map((item) => <li key={item.id} className={item.id === activeConversationId ? "active" : ""}><button className="dt-chat-history-select" onClick={() => { setShowHistory(false); onSelectConversation(item.id); }} title={item.title}>{item.title}</button><button className="dt-chat-history-delete" onClick={() => void deleteItem(item)} aria-label={`Delete ${item.title}`}><Trash2 size={14} /></button></li>)}</ul> : !historyError && <p className="dt-chat-history-empty">No conversations yet. Start a chat to see it here.</p>}</aside> : <><ChatMessages messages={messages} isLoading={isLoading && !!activeConversationId} isTyping={isSending} onSelect={onSend} onRetry={onRetry} /><ChatInput disabled={isSending || isLoading} onSend={onSend} /></>}</section>;
}
