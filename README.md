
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

## Live Demo
https://resume-analyzer-63d57ce2.fastapicloud.dev/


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

