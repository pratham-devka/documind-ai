import { useCallback, useEffect, useState } from "react";
import Sidebar from "./components/Sidebar.jsx";
import ChatWindow from "./components/ChatWindow.jsx";
import ChatInput from "./components/ChatInput.jsx";
import { askQuestion, deleteDocument, fetchDocuments, getErrorMessage, uploadPdf } from "./services/api.js";
import "./App.css";

export default function App() {
  const [documents, setDocuments] = useState([]); // PDFs stored in the backend
  const [messages, setMessages] = useState([]); // the chat history
  const [loading, setLoading] = useState(false); // true while waiting for an answer
  const [uploading, setUploading] = useState(false); // true while a PDF is uploading
  const [sidebarError, setSidebarError] = useState(""); // error text shown in the sidebar

  function addMessage(message) {
    setMessages((prev) => [...prev, message]);
  }

  // Ask the backend which documents it has stored
  const loadDocuments = useCallback(async () => {
    try {
      setDocuments(await fetchDocuments());
    } catch (error) {
      setSidebarError(getErrorMessage(error));
    }
  }, []);

  // Runs once when the page opens, so documents saved earlier reappear after a restart
  useEffect(() => {
    loadDocuments();
  }, [loadDocuments]);

  async function handleUpload(file) {
    setSidebarError("");
    setUploading(true);
    try {
      await uploadPdf(file);
      await loadDocuments();
    } catch (error) {
      setSidebarError(getErrorMessage(error));
    } finally {
      setUploading(false);
    }
  }

  async function handleDelete(documentId) {
    const doc = documents.find((d) => d.document_id === documentId);
    if (!window.confirm(`Delete "${doc?.filename}" and its stored data?`)) return;
    setSidebarError("");
    try {
      await deleteDocument(documentId);
      await loadDocuments();
    } catch (error) {
      setSidebarError(getErrorMessage(error));
    }
  }

  async function handleSend(question) {
    addMessage({ role: "user", text: question });
    setLoading(true);
    try {
      const data = await askQuestion(question);
      addMessage({ role: "assistant", text: data.answer, sources: data.sources });
    } catch (error) {
      addMessage({ role: "error", text: getErrorMessage(error) });
    } finally {
      setLoading(false);
    }
  }

  return (
    <div className="app">
      <Sidebar
        documents={documents}
        uploading={uploading}
        error={sidebarError}
        onUpload={handleUpload}
        onError={setSidebarError}
        onDelete={handleDelete}
      />
      <main className="chat">
        <ChatWindow messages={messages} loading={loading} hasDocuments={documents.length > 0} />
        <ChatInput
          onSend={handleSend}
          disabled={loading || uploading || documents.length === 0}
          hasDocuments={documents.length > 0}
        />
      </main>
    </div>
  );
}