import { PawPrint, X } from "lucide-react";

export default function ChatbotToggle({ open, hasNotification, onClick, buttonRef }: { open: boolean; hasNotification: boolean; onClick: () => void; buttonRef: React.RefObject<HTMLButtonElement | null> }) {
  return <button ref={buttonRef} type="button" onClick={onClick} aria-label={open ? "Close Dog Territory assistant" : "Open Dog Territory assistant"} aria-expanded={open} className="dt-chat-toggle">
    {open ? <X size={22} strokeWidth={2} /> : <PawPrint size={27} strokeWidth={2.1} style={{ transform: "translateY(-1px)" }} />}
    {!open && hasNotification && <span className="dt-chat-notification-badge" aria-hidden="true" />}
  </button>;
}
