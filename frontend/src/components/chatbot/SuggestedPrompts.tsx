import { ArrowUpRight } from "lucide-react";

const prompts = ["How can I report a street dog?", "How does dog vaccination work?", "How can I become a volunteer?", "How can I track a reported dog?"];

export default function SuggestedPrompts({ onSelect }: { onSelect: (prompt: string) => void }) {
  return <div className="dt-chat-prompts"><p>Explore a topic</p>{prompts.map((prompt) => <button key={prompt} onClick={() => onSelect(prompt)}>{prompt}<span aria-hidden="true"><ArrowUpRight size={16} strokeWidth={1.8} /></span></button>)}</div>;
}
