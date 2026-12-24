import { RotateCcw, X } from "lucide-react";

export default function ChatHeader({ onClose, onReset }: { onClose: () => void; onReset: () => void }) {
  return <header className="dt-chat-header">
    <div className="dt-chat-avatar" aria-hidden="true">DT</div>
    <div className="dt-chat-title"><strong>Dog Territory AI</strong><span><i /> Here to help</span></div>
    <button className="dt-chat-icon-button" onClick={onReset} aria-label="Start a new chat"><RotateCcw size={17} /></button>
    <button className="dt-chat-icon-button" onClick={onClose} aria-label="Close chat"><X size={20} /></button>
  </header>;
}
