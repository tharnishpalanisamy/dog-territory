import { MessageCircle, PawPrint, X } from "lucide-react";

export default function ChatbotToggle({ open, onClick, buttonRef }: { open: boolean; onClick: () => void; buttonRef: React.RefObject<HTMLButtonElement | null> }) {
  return <button ref={buttonRef} type="button" onClick={onClick} aria-label={open ? "Close Dog Territory assistant" : "Open Dog Territory assistant"} aria-expanded={open} className="dt-chat-toggle">
    {open ? <X size={22} strokeWidth={2} /> : <span className="dt-chat-toggle-mark"><PawPrint size={23} strokeWidth={2.2} /><MessageCircle size={12} strokeWidth={2.5} /></span>}
  </button>;
}
