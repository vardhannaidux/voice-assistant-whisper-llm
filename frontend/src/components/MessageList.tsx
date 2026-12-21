import { useEffect, useRef } from "react";
import type { Message } from "../api";
import { speak } from "../speech";

export default function MessageList({ messages }: { messages: Message[] }) {
  const endRef = useRef<HTMLDivElement>(null);

  useEffect(() => {
    endRef.current?.scrollIntoView({ block: "end" });
  }, [messages]);

  if (messages.length === 0) {
    return (
      <div className="welcome">
        <h2>Ask me anything, out loud.</h2>
        <p>Speak in any language. I'll answer in the same one.</p>
      </div>
    );
  }

  return (
    <div className="messages" aria-live="polite">
      {messages.map(({ id, role, content, language }) => (
        <article key={id} className={`message ${role}`}>
          <p dir="auto">{content}</p>
          {role === "assistant" && <button onClick={() => speak(content, language)}>Play</button>}
        </article>
      ))}
      <div ref={endRef} />
    </div>
  );
}
