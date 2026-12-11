import io
from pathlib import Path
from pypdf import PdfReader

MAX_FILE_SIZE_BYTES = 5 * 1024 * 1024

def extract_text_from_pdf(file_bytes: bytes, filename: str) -> str:
    if Path(filename).suffix.lower() != ".pdf":
        raise ValueError("File must be a PDF.")

    if not file_bytes:
        raise ValueError("Uploaded PDF file is empty.")
    if len(file_bytes) > MAX_FILE_SIZE_BYTES:
        raise ValueError("PDF file size exceeds 5 MB limit.")

    try:
        reader = PdfReader(io.BytesIO(file_bytes))
        extracted_text = []

        for page in reader.pages:
            text = page.extract_text()
            if text and text.strip():
                extracted_text.append(text.strip())

        if not extracted_text:
            raise ValueError("No extractable text found. PDF may contain scanned images.")

        return " ".join(" ".join(extracted_text).split())

    except ValueError:
        raise
    except Exception as e:
        raise ValueError(f"Error reading PDF: {e}") from e
