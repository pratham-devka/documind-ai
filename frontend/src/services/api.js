import axios from "axios";

// Where the FastAPI backend runs. (Not a secret, so it is fine in frontend code.)
const API_URL = import.meta.env.VITE_API_URL || "http://127.0.0.1:8000";

const client = axios.create({
  baseURL: API_URL,
  timeout: 30000, // give up after 30 seconds unless a call sets its own limit
});

// Turn any Axios error into one short, friendly sentence for the screen.
export function getErrorMessage(error) {
  if (error.code === "ECONNABORTED") {
    return "The request took too long. Please try again.";
  }
  if (error.response) {
    // The backend answered with an error. Our backend puts its message in "detail".
    const detail = error.response.data?.detail;
    if (typeof detail === "string") return detail;
    if (Array.isArray(detail)) return "Invalid input. Please check your question and try again.";
    return `Server error (status ${error.response.status}).`;
  }
  if (error.request) {
    // The request left the browser but nothing came back.
    return `Cannot reach the backend at ${API_URL}. Is it running?`;
  }
  return "Something went wrong. Please try again.";
}

export async function fetchDocuments() {
  const response = await client.get("/documents");
  return response.data.documents;
}

export async function uploadPdf(file) {
  const form = new FormData();
  form.append("file", file); // "file" must match the parameter name in FastAPI's /upload
  // The first upload loads the embedding model, so allow up to 3 minutes.
  const response = await client.post("/upload", form, { timeout: 180000 });
  return response.data;
}

export async function askQuestion(question) {
  const response = await client.post("/chat", { question }, { timeout: 90000 });
  return response.data; // { answer, sources }
}

export async function deleteDocument(documentId) {
  const response = await client.delete(`/documents/${documentId}`);
  return response.data;
}