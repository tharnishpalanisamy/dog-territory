import { PawPrint, RotateCcw, X } from "lucide-react";

export default function ChatHeader({ onClose, onReset }: { onClose: () => void; onReset: () => void }) {
  return <header className="dt-chat-header">
    <div className="dt-chat-avatar" aria-hidden="true"><PawPrint size={21} strokeWidth={2} /></div>
    <div className="dt-chat-title"><strong>Dog Territory Assistant</strong><span><i /> Community care assistant</span></div>
    <button className="dt-chat-icon-button" onClick={onReset} aria-label="Start a new chat"><RotateCcw size={16} strokeWidth={1.9} /></button>
    <button className="dt-chat-icon-button" onClick={onClose} aria-label="Close chat"><X size={19} strokeWidth={1.9} /></button>
  </header>;
}
