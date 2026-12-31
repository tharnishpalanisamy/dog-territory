import { useState, type FormEvent } from "react";
import { Check, Clock3, MessageSquarePlus, Pencil, Trash2, X } from "lucide-react";
import ChatHeader from "./ChatHeader";
import ChatInput from "./ChatInput";
import ChatMessages from "./ChatMessages";
import type { ChatMessage, Conversation } from "../../types/chat";

interface ChatWindowProps {
  messages: ChatMessage[];
  conversations: Conversation[];
  activeConversationId: string | null;
  isLoading: boolean;
  isSending: boolean;
  historyError: string | null;
  onClose: () => void;
  onReset: () => void;
  onHistoryRefresh: () => void;
  onSelectConversation: (id: string) => void;
  onDeleteConversation: (id: string) => Promise<void>;
  onRenameConversation: (id: string, title: string) => Promise<void>;
  onSend: (text: string) => void;
  onRetry: (text: string, id: string) => void;
}

export default function ChatWindow(props: ChatWindowProps) {
  const [showHistory, setShowHistory] = useState(false);
  const [deleteError, setDeleteError] = useState<string | null>(null);
  const [renameError, setRenameError] = useState<string | null>(null);
  const [renamingId, setRenamingId] = useState<string | null>(null);
  const [renameValue, setRenameValue] = useState("");
  const [isSavingRename, setIsSavingRename] = useState(false);

  const openHistory = () => {
    setShowHistory((value) => !value);
    props.onHistoryRefresh();
  };

  const startRename = (item: Conversation) => {
    setRenameError(null);
    setRenamingId(item.id);
    setRenameValue(item.title);
  };

  const cancelRename = () => {
    setRenamingId(null);
    setRenameValue("");
    setRenameError(null);
  };

  const saveRename = async (event: FormEvent<HTMLFormElement>, item: Conversation) => {
    event.preventDefault();
    const title = renameValue.trim();
    if (!title) {
      setRenameError("Enter a conversation name.");
      return;
    }
    setIsSavingRename(true);
    setRenameError(null);
    try {
      await props.onRenameConversation(item.id, title);
      cancelRename();
    } catch {
      setRenameError("Could not rename this conversation. Please try again.");
    } finally {
      setIsSavingRename(false);
    }
  };

  const deleteItem = async (item: Conversation) => {
    if (!window.confirm(`Delete “${item.title}”? This cannot be undone.`)) return;
    setDeleteError(null);
    try {
      await props.onDeleteConversation(item.id);
    } catch {
      setDeleteError("Could not delete this conversation. Please try again.");
    }
  };

  return <section className="dt-chat-window" aria-label="Dog Territory AI chat">
    <ChatHeader
      onClose={props.onClose}
      onReset={() => { setShowHistory(false); props.onReset(); }}
      onHistory={openHistory}
    />
    {showHistory ? <aside className="dt-chat-history" aria-label="Conversation history">
      <div className="dt-chat-history-head">
        <strong><Clock3 size={15} /> Recent conversations</strong>
        <button className="dt-chat-icon-button" onClick={() => { setShowHistory(false); props.onReset(); }} aria-label="New chat">
          <MessageSquarePlus size={16} />
        </button>
      </div>
      {props.historyError && <p className="dt-chat-history-error">{props.historyError}</p>}
      {deleteError && <p className="dt-chat-history-error">{deleteError}</p>}
      {renameError && <p className="dt-chat-history-error" role="alert">{renameError}</p>}
      {props.isLoading && !props.conversations.length ? <p className="dt-chat-history-empty">Loading conversations…</p> : props.conversations.length ? <ul>
        {props.conversations.map((item) => <li key={item.id} className={item.id === props.activeConversationId ? "active" : ""}>
          {renamingId === item.id ? <form className="dt-chat-history-rename" onSubmit={(event) => void saveRename(event, item)}>
            <input
              autoFocus
              aria-label="Conversation name"
              maxLength={150}
              value={renameValue}
              disabled={isSavingRename}
              onChange={(event) => setRenameValue(event.target.value)}
              onKeyDown={(event) => { if (event.key === "Escape") cancelRename(); }}
            />
            <button className="dt-chat-history-action save" type="submit" aria-label="Save conversation name" disabled={isSavingRename}>
              <Check size={15} />
            </button>
            <button className="dt-chat-history-action" type="button" onClick={cancelRename} aria-label="Cancel rename" disabled={isSavingRename}>
              <X size={15} />
            </button>
          </form> : <>
            <button className="dt-chat-history-select" onClick={() => { setShowHistory(false); props.onSelectConversation(item.id); }} title={item.title}>
              {item.title}
            </button>
            <button className="dt-chat-history-action" onClick={() => startRename(item)} aria-label={`Rename ${item.title}`} title="Rename conversation">
              <Pencil size={14} />
            </button>
            <button className="dt-chat-history-action delete" onClick={() => void deleteItem(item)} aria-label={`Delete ${item.title}`} title="Delete conversation">
              <Trash2 size={14} />
            </button>
          </>}
        </li>)}
      </ul> : !props.historyError && <p className="dt-chat-history-empty">No conversations yet. Start a chat to see it here.</p>}
    </aside> : <>
      <ChatMessages messages={props.messages} isLoading={props.isLoading && !!props.activeConversationId} isTyping={props.isSending} onSelect={props.onSend} onRetry={props.onRetry} />
      <ChatInput disabled={props.isSending || props.isLoading} onSend={props.onSend} />
    </>}
  </section>;
}
