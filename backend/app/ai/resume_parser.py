import io
import os
from typing import Optional, Union
from app.ai.text_processor import text_processor

try:
    import pypdf
    PYPDF_AVAILABLE = True
except ImportError:
    PYPDF_AVAILABLE = False

try:
    import docx
    DOCX_AVAILABLE = True
except ImportError:
    DOCX_AVAILABLE = False


class ResumeParser:
    """
    Secure resume text extraction service for PDF and DOCX files.
    Reads binary content safely, extracts clean plaintext, and isolates
    untrusted document payloads.
    """

    def extract_text_from_bytes(
        self,
        content: bytes,
        file_extension: str = ".pdf"
    ) -> str:
        """
        Extract normalized plaintext from raw file bytes based on file extension.
        """
        if not content or len(content) == 0:
            return ""

        ext = file_extension.lower().strip()
        if not ext.startswith("."):
            ext = "." + ext

        if ext == ".pdf":
            return self.extract_text_from_pdf(content)
        elif ext in (".docx", ".doc"):
            return self.extract_text_from_docx(content)
        else:
            # Fallback plain text decoding
            try:
                raw_text = content.decode("utf-8", errors="ignore")
                return text_processor.clean_text(raw_text)
            except Exception:
                return ""

    def extract_text_from_pdf(self, content_or_path: Union[bytes, str]) -> str:
        """
        Extract text from PDF file bytes or file path.
        """
        if not PYPDF_AVAILABLE:
            return ""

        text_parts = []
        try:
            if isinstance(content_or_path, bytes):
                stream = io.BytesIO(content_or_path)
                reader = pypdf.PdfReader(stream)
            else:
                if not os.path.exists(content_or_path):
                    return ""
                reader = pypdf.PdfReader(content_or_path)

            # Check if encrypted
            if reader.is_encrypted:
                try:
                    # Attempt decrypt with empty password for standard protected PDFs
                    reader.decrypt("")
                except Exception:
                    return ""

            for page in reader.pages:
                page_text = page.extract_text()
                if page_text:
                    text_parts.append(page_text)

        except Exception:
            # Return whatever was parsed so far or empty string on corrupt file
            pass

        full_text = "\n".join(text_parts)
        return text_processor.clean_text(full_text)

    def extract_text_from_docx(self, content_or_path: Union[bytes, str]) -> str:
        """
        Extract text from DOCX file bytes or file path.
        """
        if not DOCX_AVAILABLE:
            return ""

        text_parts = []
        try:
            if isinstance(content_or_path, bytes):
                stream = io.BytesIO(content_or_path)
                doc = docx.Document(stream)
            else:
                if not os.path.exists(content_or_path):
                    return ""
                doc = docx.Document(content_or_path)

            # Extract from paragraphs
            for paragraph in doc.paragraphs:
                if paragraph.text and paragraph.text.strip():
                    text_parts.append(paragraph.text)

            # Extract from tables (resumes often use tables for education/skills)
            for table in doc.tables:
                for row in table.rows:
                    for cell in row.cells:
                        if cell.text and cell.text.strip():
                            text_parts.append(cell.text)

        except Exception:
            # Return whatever was parsed so far or empty on corrupt file
            pass

        full_text = "\n".join(text_parts)
        return text_processor.clean_text(full_text)


resume_parser = ResumeParser()
