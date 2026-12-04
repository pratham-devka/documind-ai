import { useState } from "react";
import Sidebar from "./components/Sidebar.jsx";
import ChatWindow from "./components/ChatWindow.jsx";
import ChatInput from "./components/ChatInput.jsx";
import "./App.css";

// PHASE 4: the data below is FAKE, so we can see the interface working.
// In Phase 5 we replace the fake parts with real calls to the FastAPI backend.

export default function App() {
  const [documents, setDocuments] = useState([]); // uploaded PDFs shown in the sidebar
  const [messages, setMessages] = useState([]); // the chat history
  const [loading, setLoading] = useState(false); // true while "waiting for the AI"
  const [uploading, setUploading] = useState(false); // true while a PDF is "uploading"
  const [uploadError, setUploadError] = useState(""); // error text shown in the sidebar

  function addMessage(message) {
    setMessages((prev) => [...prev, message]);
  }

  // FAKE upload: waits a moment, then adds the file to the sidebar list
  function handleUpload(file) {
    setUploadError("");
    if (documents.some((d) => d.filename === file.name)) {
      setUploadError(`"${file.name}" is already uploaded.`);
      return;
    }
    setUploading(true);
    setTimeout(() => {
      setDocuments((prev) => [
        ...prev,
        { document_id: String(Date.now()), filename: file.name, pages: 3, chunks: 5 },
      ]);
      setUploading(false);
    }, 800);
  }

  function handleDelete(documentId) {
    setDocuments((prev) => prev.filter((d) => d.document_id !== documentId));
  }

  // FAKE chat: shows the question, waits, then shows a made-up answer with sources
  function handleSend(question) {
    addMessage({ role: "user", text: question });
    setLoading(true);
    setTimeout(() => {
      if (question.toLowerCase().includes("error")) {
        addMessage({ role: "error", text: "This is a sample error message (you typed the word 'error')." });
      } else {
        const file = documents[0]?.filename ?? "sample.pdf";
        addMessage({
          role: "assistant",
          text: "This is a fake answer. In Phase 5 the real answer from your PDF will appear here.",
          sources: [
            { filename: file, page: 1, score: 0.54 },
            { filename: file, page: 3, score: 0.36 },
          ],
        });
      }
      setLoading(false);
    }, 1200);
  }

  return (
    <div className="app">
      <Sidebar
        documents={documents}
        uploading={uploading}
        error={uploadError}
        onUpload={handleUpload}
        onError={setUploadError}
        onDelete={handleDelete}
      />
      <main className="chat">
        <ChatWindow messages={messages} loading={loading} hasDocuments={documents.length > 0} />
        <ChatInput onSend={handleSend} disabled={loading || documents.length === 0} hasDocuments={documents.length > 0} />
      </main>
    </div>
  );
}