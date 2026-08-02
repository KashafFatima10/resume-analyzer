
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

