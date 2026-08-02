---
title: AI Resume Analyzer
emoji: 📄
colorFrom: yellow
colorTo: gray
sdk: docker
app_port: 7860
pinned: false
---

# 📄 AI Resume Analyzer & Career Assistant

Upload a resume PDF → get an ATS score, missing skills, strengths/weaknesses,
suggestions, likely interview questions, and a career roadmap — all generated
by an AI "Resume Analyzer Agent" built with a real RAG pipeline.

100% free stack — no paid API required (Groq's free tier is enough).

---

## 🧱 Tech Stack (all free)

| Layer        | Technology                          | Why free                          |
|--------------|--------------------------------------|------------------------------------|
| Frontend     | Plain HTML / CSS / JS               | No framework, no build step        |
| Backend      | FastAPI                             | Open source                        |
| PDF Reading  | PyMuPDF (`fitz`)                    | Open source                        |
| Chunking     | LangChain `RecursiveCharacterTextSplitter` | Open source                 |
| Embeddings   | `sentence-transformers` (Hugging Face, `all-MiniLM-L6-v2`) | Runs locally, no API key |
| Vector DB    | ChromaDB                            | Open source, local, persistent     |
| LLM          | Groq (`llama-3.1-8b-instant`)       | Free tier at console.groq.com      |

---

## 📁 Folder Structure

```
resume-analyzer/
├── app.py                   # FastAPI entry point
├── requirements.txt
├── .env.example              # copy to .env and add your Groq key
├── uploads/                  # uploaded PDFs land here
├── chroma_db/                 # persistent vector database
│
├── routes/
│   ├── upload.py             # POST /upload
│   └── analyze.py            # POST /analyze/{resume_id}
│
├── services/
│   ├── pdf_loader.py          # PDF -> text
│   ├── splitter.py            # text -> chunks
│   ├── embedding.py           # chunks -> vectors (local, free)
│   ├── vector_store.py        # ChromaDB read/write
│   ├── retriever.py           # RAG retrieval layer
│   ├── llm.py                 # Groq API wrapper
│   └── analyzer.py            # prompt + LLM call + JSON parsing
│
├── prompts/
│   └── resume_prompt.txt      # the analysis prompt template
│
├── templates/
│   └── index.html             # frontend page
└── static/
    ├── style.css               # design system
    └── script.js                # upload/analyze/render logic
```

---

## 🚀 Setup (step by step)

### 1. Get a free Groq API key
Go to **https://console.groq.com/keys**, sign up (free), and create a key.

### 2. Install dependencies

```bash
cd resume-analyzer
python -m venv venv
source venv/bin/activate          # Windows: venv\Scripts\activate
pip install -r requirements.txt
```

> First run will also download the free embedding model (~80MB) automatically —
> this needs internet once, then it works fully offline.

### 3. Configure environment

```bash
cp .env.example .env
```

Open `.env` and paste your Groq key:

```
GROQ_API_KEY=gsk_xxxxxxxxxxxxxxxxxxxx
```

### 4. Run the app

```bash
uvicorn app:app --reload
```

Open **http://127.0.0.1:8000** in your browser.

### 5. Use it
1. Drop your resume PDF in the scanner box.
2. Click **Scan resume**.
3. Wait a few seconds — the report appears with score, skills, gaps,
   interview questions, and a roadmap.

---

## 🧠 How it works (RAG pipeline)

```
Upload PDF
   │
   ▼
PyMuPDF extracts raw text
   │
   ▼
LangChain splits text into chunks
   │
   ▼
sentence-transformers embeds each chunk (free, local)
   │
   ▼
ChromaDB stores the vectors (persistent, per-resume collection)
   │
   ▼
Retriever pulls the resume's chunks back as context
   │
   ▼
Prompt template + resume context -> Groq LLM
   │
   ▼
Structured JSON report -> rendered on the frontend
```

---

## 🛠️ Notes for interview / portfolio explanation

- **Why chunking + vector DB for something as short as a resume?** It
  demonstrates the same RAG pattern used for much larger documents — every
  piece (loader, splitter, embedder, vector store, retriever) is swappable.
  `retriever.py` also exposes `get_relevant_context()`, ready for a future
  "ask a question about this resume" feature using targeted retrieval instead
  of the full document.
- **Why Groq instead of OpenAI?** Free tier, very fast inference, and the
  `langchain-groq` / `groq` SDKs are drop-in compatible with this structure.
- **Why local embeddings?** Avoids any per-request embedding cost and keeps
  the whole pipeline runnable with just one free API key (Groq).

## 🔜 Natural next steps (Phase 4/5 from the roadmap)
- Wrap `retriever -> analyzer` in a LangGraph graph
  (`Planner -> Retriever -> Analyzer` nodes) for basic agent orchestration.
- Add a "chat with your resume" endpoint using `get_relevant_context()`.
- Deploy: Dockerfile + FastAPI on Render/Railway (both have free tiers).
