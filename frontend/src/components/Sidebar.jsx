import FileUpload from "./FileUpload.jsx";

export default function Sidebar({ documents, uploading, error, onUpload, onError, onDelete }) {
  return (
    <aside className="sidebar">
      <div className="brand">
        <span className="brand-name">DocuMind AI</span>
        <span className="brand-tag">Chat with your PDFs</span>
      </div>

      <FileUpload onUpload={onUpload} onError={onError} disabled={uploading} />
            {uploading && <p className="muted">Processing your PDF… the first upload can take a minute.</p>}
      {error && <p className="error-text">{error}</p>}

      <h2 className="sidebar-title">Documents</h2>
      {documents.length === 0 ? (
        <p className="muted">No documents yet. Upload a PDF to begin.</p>
      ) : (
        <ul className="doc-list">
          {documents.map((doc) => (
            <li key={doc.document_id} className="doc-card">
              <div className="doc-info">
                <span className="doc-name" title={doc.filename}>
                  {doc.filename}
                </span>
                <span className="doc-meta">
                  {doc.pages} pages · {doc.chunks} chunks
                </span>
              </div>
              <button
                type="button"
                className="icon-btn"
                aria-label={`Delete ${doc.filename}`}
                onClick={() => onDelete(doc.document_id)}
              >
                ✕
              </button>
            </li>
          ))}
        </ul>
      )}
    </aside>
  );
}