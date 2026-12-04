import { useEffect, useRef } from "react";

function Sources({ sources }) {
  if (!sources || sources.length === 0) return null;

  // Two chunks from the same page would show the same chip twice, so keep one per file + page
  const unique = [];
  const seen = new Set();
  for (const s of sources) {
    const key = `${s.filename}|${s.page}`;
    if (!seen.has(key)) {
      seen.add(key);
      unique.push(s);
    }
  }

  return (
    <div className="sources">
      <span className="sources-label">Sources</span>
      {unique.map((s) => (
        <span
          key={`${s.filename}|${s.page}`}
          className="source-chip"
          title={`Similarity: ${s.score}${s.snippet ? "\n\n" + s.snippet + "…" : ""}`}
        >
          {s.filename} · page {s.page}
        </span>
      ))}
    </div>
  );
}

export default function ChatWindow({ messages, loading, hasDocuments }) {
  const bottomRef = useRef(null);

  // Scroll to the newest message whenever the chat changes
  useEffect(() => {
    bottomRef.current?.scrollIntoView({ behavior: "smooth" });
  }, [messages, loading]);

  if (messages.length === 0 && !loading) {
    return (
      <div className="chat-window empty-state">
        <h1>Ask your documents anything</h1>
        <p className="muted">
          {hasDocuments
            ? "Type a question below. Answers come only from your uploaded PDFs."
            : "Upload a PDF from the sidebar to get started."}
        </p>
      </div>
    );
  }

  return (
    <div className="chat-window">
      {messages.map((m, i) => (
        <div key={i} className={`message message-${m.role}`}>
          <div className="bubble">{m.text}</div>
          {m.role === "assistant" && <Sources sources={m.sources} />}
        </div>
      ))}

      {loading && (
        <div className="message message-assistant">
          <div className="bubble loading">
            <span className="spinner" aria-hidden="true" />
            Generating answer…
          </div>
        </div>
      )}
      <div ref={bottomRef} />
    </div>
  );
}