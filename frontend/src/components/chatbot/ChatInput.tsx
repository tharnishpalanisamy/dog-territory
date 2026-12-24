import { useRef, useState } from "react";
import { ArrowUp } from "lucide-react";

export default function ChatInput({ disabled, onSend }: { disabled: boolean; onSend: (text: string) => void }) {
  const [value, setValue] = useState("");
  const inputRef = useRef<HTMLTextAreaElement>(null);
  const submit = () => { const text = value.trim(); if (!text || disabled) return; setValue(""); onSend(text); };
  return <div className="dt-chat-composer"><div className="dt-chat-input-wrap"><textarea ref={inputRef} value={value} maxLength={10000} rows={1} aria-label="Message Dog Territory assistant" placeholder="Ask me anything..." disabled={disabled} onChange={(event) => { setValue(event.target.value); event.currentTarget.style.height = "auto"; event.currentTarget.style.height = `${Math.min(event.currentTarget.scrollHeight, 120)}px`; }} onKeyDown={(event) => { if (event.key === "Enter" && !event.shiftKey) { event.preventDefault(); submit(); } }} /><button type="button" onClick={submit} disabled={disabled || !value.trim()} aria-label="Send message"><ArrowUp size={19} /></button></div><div className="dt-chat-input-note"><span>Enter to send · Shift + Enter for new line</span><span>{value.length}/10,000</span></div></div>;
}
