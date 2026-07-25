from fastapi import FastAPI, UploadFile, File, HTTPException
from groq import AuthenticationError, RateLimitError
import fitz
import json

from llm_client import client
from prompt import extract_prompt

app = FastAPI()

MAX_PAGES = 3


@app.post("/extract")
async def extract_pdf(file: UploadFile = File(...)):
    document = None

    try:
        # Validate file type
        if file.content_type != "application/pdf":
            raise HTTPException(
                status_code=400,
                detail={
                    "success": False,
                    "message": "Only PDF files are allowed."
                }
            )

        # Read PDF
        pdf_bytes = await file.read()

        if not pdf_bytes:
            raise HTTPException(
                status_code=400,
                detail={
                    "success": False,
                    "message": "Uploaded PDF is empty."
                }
            )

        # Open PDF
        try:
            document = fitz.open(
                stream=pdf_bytes,
                filetype="pdf"
            )

        except Exception:
            raise HTTPException(
                status_code=422,
                detail={
                    "success": False,
                    "message": "Corrupted or invalid PDF file."
                }
            )

        page_count = len(document)

        if page_count > MAX_PAGES:
            raise HTTPException(
                status_code=413,
                detail={
                    "success": False,
                    "message": f"PDF exceeds maximum allowed pages ({MAX_PAGES})."
                }
            )

        # Extract text
        text = ""

        for page in document:
            text += page.get_text()

        if not text.strip():
            raise HTTPException(
                status_code=400,
                detail={
                    "success": False,
                    "message": "No extractable text found in PDF."
                }
            )

        # LLM Call
        response = client.chat.completions.create(
            model="llama-3.1-8b-instant",
            messages=[
                {
                    "role": "system",
                    "content": extract_prompt
                },
                {
                    "role": "user",
                    "content": text
                }
            ],
            response_format={
                "type": "json_object"
            },
            temperature=0
        )

        # Parse JSON
        try:
            structured_data = json.loads(
                response.choices[0].message.content
            )

        except json.JSONDecodeError:
            raise HTTPException(
                status_code=500,
                detail={
                    "success": False,
                    "message": "Invalid JSON returned by LLM."
                }
            )

        # Ensure required fields exist
        required_fields = [
            "title","document_type","sections","heading","content"]

        for field in required_fields:
            if field not in structured_data:
                structured_data[field] = (
                    [] if field == "questions" else ""
                )

        return {
            "success": True,
            "message": "PDF extracted successfully.",
            "filename": file.filename,
            "page_count": page_count,
            "data": structured_data
        }

    except AuthenticationError:
        raise HTTPException(
            status_code=401,
            detail={
                "success": False,
                "message": "Invalid Groq API key."
            }
        )

    except RateLimitError:
        raise HTTPException(
            status_code=429,
            detail={
                "success": False,
                "message": "Groq API quota exhausted."
            }
        )

    except HTTPException:
        raise

    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail={
                "success": False,
                "message": "Internal server error.",
                "error": str(e)
            }
        )

    finally:
        if document:
            document.close()