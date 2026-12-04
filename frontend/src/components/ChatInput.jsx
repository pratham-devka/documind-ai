import { useState } from "react";

export default function ChatInput({ onSend, disabled, hasDocuments }) {
  const [text, setText] = useState("");

  function handleSubmit(event) {
    event.preventDefault(); // stop the browser from reloading the page
    const question = text.trim();
    if (!question || disabled) return;
    onSend(question);
    setText("");
  }

  return (
    <form className="chat-input" onSubmit={handleSubmit}>
      <input
        type="text"
        value={text}
        onChange={(e) => setText(e.target.value)}
        placeholder={hasDocuments ? "Ask a question about your documents…" : "Upload a PDF first"}
        maxLength={1000}
        disabled={disabled}
      />
      <button type="submit" className="btn btn-primary" disabled={disabled || !text.trim()}>
        Send
      </button>
    </form>
  );
}