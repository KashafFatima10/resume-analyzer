"""
routes/upload.py
------------------
Handles: POST /upload

Flow:
  Receive PDF -> save to disk -> extract text -> chunk -> embed -> store in ChromaDB
"""

import os
import uuid
import traceback
from fastapi import APIRouter, UploadFile, File, HTTPException

from services.pdf_loader import extract_text_from_pdf, validate_pdf
from services.splitter import split_text_into_chunks
from services.vector_store import store_chunks

router = APIRouter()

UPLOAD_DIR = os.path.join(os.path.dirname(__file__), "..", "uploads")
os.makedirs(UPLOAD_DIR, exist_ok=True)


@router.post("/upload")
async def upload_resume(file: UploadFile = File(...)):
    if not file.filename.lower().endswith(".pdf"):
        raise HTTPException(status_code=400, detail="Only PDF files are supported.")

    resume_id = str(uuid.uuid4())
    saved_path = os.path.join(UPLOAD_DIR, f"{resume_id}.pdf")

    try:
        contents = await file.read()
        with open(saved_path, "wb") as f:
            f.write(contents)

        if not validate_pdf(saved_path):
            os.remove(saved_path)
            raise HTTPException(status_code=400, detail="Uploaded file is not a valid/readable PDF.")

        resume_text = extract_text_from_pdf(saved_path)

        if len(resume_text.strip()) < 30:
            raise HTTPException(
                status_code=400,
                detail="Could not extract enough text from this PDF (it might be a scanned image).",
            )

        chunks = split_text_into_chunks(resume_text)
        store_chunks(resume_id, chunks)

    except HTTPException:
        raise
    except Exception as e:
        print("=== /upload failed ===")
        traceback.print_exc()
        raise HTTPException(status_code=500, detail=f"Upload processing failed: {e}")

    return {
        "resume_id": resume_id,
        "message": "Resume uploaded and processed successfully.",
        "chunks_created": len(chunks),
        "preview": resume_text[:300],
    }
