# DocuMind AI

Chat with your PDFs. Upload a document, ask a question in plain English, and get an answer taken **only from your document**, with the **file name and page number** shown as the source.

It is a RAG (Retrieval-Augmented Generation) app built entirely with free tools.

---

## The idea in 3 sentences

1. An AI model like ChatGPT doesn't know what is inside *your* PDF, and it can make things up.
2. So we first **search** the PDF for the few passages that match the question.
3. Then we give only those passages to the AI and tell it: "answer from this text only."

That is RAG: **Retrieve** the right text, then **Generate** the answer from it.

---

## How it works

**When you upload a PDF**

```text
PDF  ->  text of each page  ->  small chunks  ->  numbers (embeddings)  ->  saved in ChromaDB
```

**When you ask a question**

```text
Question  ->  numbers  ->  find the 3 closest chunks  ->  send them + question to Groq  ->  answer + sources
```

| Step | What it means |
|---|---|
| **Chunking** | A page is cut into small pieces (about 380 words, with 40 words repeated between neighbours) so we can find just the relevant part. The overlap stops a sentence from being cut in half. |
| **Embedding** | A piece of text turned into 384 numbers that capture its *meaning*. Texts with similar meaning get similar numbers. |
| **ChromaDB** | The database that stores each chunk, its numbers, and its file name and page. It is saved on disk, so data survives restarts. |
| **Similarity search** | We compare the question's numbers with every chunk's numbers (cosine similarity) and take the top 3. |
| **Groq** | The cloud service that runs the AI model. It receives the 3 chunks and the question, and writes the answer. |

---

## Why the AI doesn't make things up

- **Threshold:** if even the best chunk is not related to the question, we don't call the AI at all. The app says it could not find the answer.
- **Strict instructions:** the AI is told to use only the given text and to say "not found" if the answer isn't there.
- **Low temperature (0.2):** keeps answers factual rather than creative.
- **Visible sources:** every answer shows its file and page, so you can check it.

---

## Tech stack

| Part | Tool | Why |
|---|---|---|
| Frontend | React + Vite, Axios | Simple chat interface; Axios sends requests to the backend |
| Backend | Python, FastAPI, Uvicorn | Fast to build, and auto-generates a test page (Swagger UI) |
| PDF reading | PyMuPDF | Extracts text page by page, so we keep page numbers |
| Embeddings | all-MiniLM-L6-v2 | Small, free, runs on a laptop with no API |
| Vector database | ChromaDB | Free, local, stores vectors with labels |
| AI model | Groq (free tier) | Fast hosted model. The model ID is set in `.env`, not in code |

**Why no LangChain?** Writing the pipeline directly in Python keeps every step visible and easy to explain.

---

## API endpoints

| Method | Endpoint | What it does |
|---|---|---|
| GET | `/health` | Checks the backend is running and configured |
| POST | `/upload` | Takes a PDF, then extracts, chunks, embeds and stores it |
| GET | `/documents` | Lists uploaded documents |
| POST | `/chat` | Takes a question, returns an answer and sources |
| DELETE | `/documents/{document_id}` | Deletes a document and its vectors |

---

## Run it yourself

**Prerequisites:** Python 3.11 or 3.12, Node.js 20.19+ (or 22.12+), Git, and a free [Groq](https://console.groq.com) account.

**1. Backend**

```bash
cd backend
python -m venv venv
# Windows: .\venv\Scripts\Activate.ps1      Mac/Linux: source venv/bin/activate
pip install -r requirements.txt
cp .env.example .env        # Windows: copy .env.example .env
```

Open `backend/.env` and fill in your values:

```env
GROQ_API_KEY=your_groq_api_key_here
GROQ_MODEL=your_groq_model_id_here
```

Use a text chat model that is available on your Groq account. Never commit `.env`.

```bash
python test_groq.py          # checks your key and model
uvicorn main:app --reload    # starts the API at http://127.0.0.1:8000
```

The first upload downloads the embedding model (about 80 MB) once.

**2. Frontend** (in a second terminal)

```bash
cd frontend
npm install
npm run dev
```

Open http://localhost:5173

**3. Test** (backend running)

```bash
cd backend
python smoke_test.py
```

---

## Project structure

```text
documind-ai/
  backend/
    main.py             API endpoints
    config.py           settings (chunk size, top 3, limits)
    smoke_test.py       end-to-end test
    services/
      pdf_loader.py     PDF -> text per page
      chunking.py       text -> chunks
      embeddings.py     text -> numbers
      vector_store.py   save and search in ChromaDB
      rag_pipeline.py   the full RAG flow + Groq call
  frontend/
    src/
      App.jsx           main screen and logic
      services/api.js   talks to the backend
      components/       Sidebar, ChatWindow, ChatInput, FileUpload
```

---

## Limitations

- Works only with text-based PDFs. Scanned PDFs (images) are not supported.
- No chat memory: each question is answered on its own.
- No user accounts: everyone using the backend sees the same documents.

## Future improvements

- Chat memory for follow-up questions
- Streaming answers as they are written
- OCR for scanned PDFs
- Better search by combining keywords with meaning, plus a reranker
- Questions about one selected document
- Docker deployment
