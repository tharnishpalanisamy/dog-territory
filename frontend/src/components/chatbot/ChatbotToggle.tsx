import { MessageCircle, X } from "lucide-react";

export default function ChatbotToggle({ open, onClick, buttonRef }: { open: boolean; onClick: () => void; buttonRef: React.RefObject<HTMLButtonElement | null> }) {
  return <button ref={buttonRef} type="button" onClick={onClick} aria-label={open ? "Close Dog Territory assistant" : "Open Dog Territory assistant"} aria-expanded={open} className="dt-chat-toggle">
    {open ? <X size={23} /> : <MessageCircle size={25} />}
  </button>;
}
