import io
import os
import re
import uuid
import zipfile
from pathlib import Path
from typing import List, Optional, Tuple
from fastapi import HTTPException, UploadFile, status
from fastapi.responses import FileResponse
from sqlalchemy import desc, update
from sqlalchemy.orm import Session

from app.core.config import settings
from app.models.application import Application
from app.models.resume import Resume
from app.models.user import User, UserRole
from app.schemas.resume import ResumeResponse, ResumeSummary
from app.services.storage_service import LocalStorageService, local_storage_service


ALLOWED_EXTENSIONS = {".pdf", ".docx"}

ALLOWED_MIME_TYPES = {
    "application/pdf",
    "application/vnd.openxmlformats-officedocument.wordprocessingml.document",
    # Common client variants for docx
    "application/x-zip-compressed",
    "application/octet-stream",
    "application/zip",
}

PDF_MIME_TYPES = {"application/pdf", "application/x-pdf"}
DOCX_MIME_TYPES = {
    "application/vnd.openxmlformats-officedocument.wordprocessingml.document",
    "application/x-zip-compressed",
    "application/octet-stream",
    "application/zip",
}


class ResumeService:
    """
    Production-ready resume upload and management service.
    Enforces strict MIME and magic byte verification, 5MB file limits,
    safe storage isolation, atomic file cleanup, and owner/company RBAC.
    """

    def __init__(self, storage_service: LocalStorageService = None):
        self.storage = storage_service or local_storage_service
        self.max_size_bytes = settings.MAX_RESUME_SIZE_MB * 1024 * 1024

    def sanitize_filename(self, filename: str) -> str:
        """
        Sanitize candidate original filename to prevent path traversal and shell injection.
        Only metadata uses this filename; internal storage uses UUIDs.
        """
        if not filename:
            return "resume.pdf"

        # Remove directory paths (both unix and windows)
        clean_name = os.path.basename(filename.replace("\\", "/"))
        # Strip dangerous characters
        clean_name = re.sub(r'[\x00-\x1f\x7f-\x9f]', '', clean_name)
        clean_name = re.sub(r'[^\w\s\.\(\)\-_]', '_', clean_name).strip()

        if not clean_name or clean_name in {".", ".."}:
            clean_name = "resume"

        # Truncate if excessively long
        if len(clean_name) > 200:
            name_part, ext_part = os.path.splitext(clean_name)
            clean_name = f"{name_part[:190]}{ext_part}"

        return clean_name

    def validate_file(self, filename: str, content_type: Optional[str], content: bytes) -> Tuple[str, str, int]:
        """
        Validate file extension, MIME type, file size, and magic byte signatures.
        Returns: (file_extension, canonical_mime_type, file_size)
        """
        # Check null bytes in filename
        if "\x00" in (filename or ""):
            raise HTTPException(
                status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
                detail="Null bytes are prohibited in filenames."
            )

        # 1. File size check
        file_size = len(content)
        if file_size == 0:
            raise HTTPException(
                status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
                detail="Uploaded file is empty. Please provide a valid resume file."
            )

        if file_size > self.max_size_bytes:
            raise HTTPException(
                status_code=status.HTTP_413_REQUEST_ENTITY_TOO_LARGE,
                detail=f"Resume file size ({file_size / (1024 * 1024):.2f} MB) exceeds maximum allowed limit of {settings.MAX_RESUME_SIZE_MB} MB."
            )

        # 2. Extension check
        ext = os.path.splitext(filename)[1].lower()
        if ext not in ALLOWED_EXTENSIONS:
            raise HTTPException(
                status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
                detail=f"Unsupported file format '{ext}'. Only .pdf and .docx documents are accepted."
            )

        # 3. MIME type validation
        normalized_content_type = (content_type or "").lower().split(";")[0].strip()

        # Reject explicitly disallowed mime types
        disallowed_mimes = [
            "text/html", "application/x-msdownload", "application/javascript",
            "text/javascript", "text/plain", "image/", "video/", "audio/", "application/x-sh"
        ]
        for dm in disallowed_mimes:
            if dm in normalized_content_type:
                raise HTTPException(
                    status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
                    detail=f"Invalid MIME type '{normalized_content_type}'. Executables, scripts, and media are prohibited."
                )

        if ext == ".pdf":
            # PDF validation
            if normalized_content_type and normalized_content_type not in PDF_MIME_TYPES:
                raise HTTPException(
                    status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
                    detail=f"Declared Content-Type '{normalized_content_type}' does not match PDF format."
                )
            # Magic byte verification: must start with %PDF-
            if not content.startswith(b"%PDF-"):
                raise HTTPException(
                    status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
                    detail="Corrupted or invalid PDF file. File signature does not start with '%PDF-'."
                )
            canonical_mime = "application/pdf"

        elif ext == ".docx":
            # DOCX validation: must be a valid zip and contain Office Open XML document structure
            if not content.startswith(b"PK\x03\x04"):
                raise HTTPException(
                    status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
                    detail="Invalid DOCX file signature. Must be a valid Office Open XML ZIP package."
                )

            try:
                with zipfile.ZipFile(io.BytesIO(content)) as zf:
                    namelist = zf.namelist()
                    # Check for standard Word OpenXML contents
                    has_document = any(name.startswith("word/") for name in namelist)
                    has_content_types = "[Content_Types].xml" in namelist
                    if not (has_document or has_content_types):
                        raise HTTPException(
                            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
                            detail="Invalid DOCX document. Archive does not contain valid Word document XML components."
                        )
            except zipfile.BadZipFile:
                raise HTTPException(
                    status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
                    detail="Corrupted or invalid DOCX archive file."
                )

            canonical_mime = "application/vnd.openxmlformats-officedocument.wordprocessingml.document"

        else:
            raise HTTPException(
                status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
                detail=f"File extension '{ext}' is not supported."
            )

        return ext, canonical_mime, file_size

    def upload_resume(
        self,
        db: Session,
        user: User,
        upload_file: UploadFile,
        set_default: bool = False,
    ) -> Resume:
        """
        Upload and securely store a new candidate resume.
        Enforces user role, limits, magic bytes, safe UUID filenames, and atomic rollback.
        """
        if user.role != UserRole.JOB_SEEKER:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Only job seekers can upload and manage resumes."
            )

        raw_filename = upload_file.filename or "resume.pdf"
        if "\x00" in raw_filename:
            raise HTTPException(
                status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
                detail="Null bytes are prohibited in filenames."
            )
        clean_filename = self.sanitize_filename(raw_filename)

        # Read file binary
        try:
            content = upload_file.file.read()
        except Exception as e:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Failed to read uploaded file: {str(e)}"
            )

        # Validate file
        file_ext, mime_type, file_size = self.validate_file(
            clean_filename,
            upload_file.content_type,
            content
        )

        # Generate safe internal UUID storage name
        stored_filename = f"{uuid.uuid4().hex}{file_ext}"

        # Save physical file to storage
        saved_path = ""
        try:
            saved_path = self.storage.save_file(content, stored_filename)
        except Exception as e:
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail="Failed to store uploaded file on the server."
            )

        # Determine if this should be default resume
        existing_resumes_count = db.query(Resume).filter(Resume.user_id == user.id).count()
        make_default = set_default or (existing_resumes_count == 0)

        # If setting as default, unset existing default resumes
        if make_default:
            db.query(Resume).filter(
                Resume.user_id == user.id,
                Resume.is_default == True
            ).update({"is_default": False, "is_primary": False})

        resume = Resume(
            user_id=user.id,
            original_filename=clean_filename,
            stored_filename=stored_filename,
            storage_path=saved_path,
            file_size=file_size,
            mime_type=mime_type,
            file_extension=file_ext,
            is_default=make_default,
        )

        try:
            db.add(resume)
            db.commit()
            db.refresh(resume)
            return resume
        except Exception as e:
            db.rollback()
            # Clean up stored physical file on database failure
            if saved_path:
                self.storage.delete_file(saved_path)
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail="Database operation failed while saving resume record."
            )

    def get_user_resumes(self, db: Session, user: User) -> List[Resume]:
        """List all resumes belonging to the authenticated job seeker."""
        if user.role != UserRole.JOB_SEEKER:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Only job seekers have a private resume library."
            )

        return (
            db.query(Resume)
            .filter(Resume.user_id == user.id)
            .order_by(desc(Resume.is_default), desc(Resume.uploaded_at))
            .all()
        )

    def get_user_resume(self, db: Session, resume_id: int, user: User) -> Resume:
        """Get resume metadata by ID ensuring ownership."""
        if user.role != UserRole.JOB_SEEKER:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Only job seekers can access personal resumes."
            )

        resume = db.query(Resume).filter(Resume.id == resume_id).first()
        if not resume:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Resume not found."
            )

        if resume.user_id != user.id:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="You do not have permission to access this resume."
            )

        return resume

    def set_default_resume(self, db: Session, resume_id: int, user: User) -> Resume:
        """Mark a candidate's resume as default and unset any existing default."""
        resume = self.get_user_resume(db, resume_id, user)

        # Unset other defaults atomically
        db.query(Resume).filter(
            Resume.user_id == user.id,
            Resume.id != resume.id
        ).update({"is_default": False, "is_primary": False})

        resume.set_as_default(True)
        db.commit()
        db.refresh(resume)
        return resume

    def replace_resume(
        self,
        db: Session,
        resume_id: int,
        user: User,
        upload_file: UploadFile
    ) -> Resume:
        """
        Replace physical file of an existing resume record.
        Validates new file, writes it first, updates DB, then deletes old physical file.
        Preserves resume ID and default status.
        """
        resume = self.get_user_resume(db, resume_id, user)

        raw_filename = upload_file.filename or "resume.pdf"
        if "\x00" in raw_filename:
            raise HTTPException(
                status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
                detail="Null bytes are prohibited in filenames."
            )
        clean_filename = self.sanitize_filename(raw_filename)

        try:
            content = upload_file.file.read()
        except Exception as e:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Failed to read uploaded replacement file: {str(e)}"
            )

        file_ext, mime_type, file_size = self.validate_file(
            clean_filename,
            upload_file.content_type,
            content
        )

        old_storage_path = resume.storage_path
        new_stored_filename = f"{uuid.uuid4().hex}{file_ext}"

        # Write new file to disk first
        try:
            new_storage_path = self.storage.save_file(content, new_stored_filename)
        except Exception:
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail="Failed to store new replacement file on the server."
            )

        # Update DB record
        resume.original_filename = clean_filename
        resume.file_name = clean_filename
        resume.stored_filename = new_stored_filename
        resume.storage_path = new_storage_path
        resume.file_url = new_storage_path
        resume.file_size = file_size
        resume.mime_type = mime_type
        resume.file_type = mime_type
        resume.file_extension = file_ext

        try:
            db.commit()
            db.refresh(resume)
        except Exception:
            db.rollback()
            # Clean up new file if DB failed
            self.storage.delete_file(new_storage_path)
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail="Database error while updating resume record."
            )

        # Delete old file only after DB commit succeeded
        if old_storage_path and old_storage_path != new_storage_path:
            self.storage.delete_file(old_storage_path)

        return resume

    def delete_resume(self, db: Session, resume_id: int, user: User) -> dict:
        """
        Delete a resume safely.
        Detaches referencing applications (SET NULL) to protect application history.
        Cleans up stored physical file from disk.
        """
        resume = self.get_user_resume(db, resume_id, user)
        was_default = resume.is_default
        storage_path = resume.storage_path

        # 1. Safely nullify references in applications table so no application is deleted
        db.query(Application).filter(Application.resume_id == resume.id).update({"resume_id": None})

        # 2. Delete database record
        db.delete(resume)
        db.commit()

        # 3. If deleted resume was default, assign default to most recent remaining resume if any
        if was_default:
            next_resume = (
                db.query(Resume)
                .filter(Resume.user_id == user.id)
                .order_by(desc(Resume.uploaded_at))
                .first()
            )
            if next_resume:
                next_resume.set_as_default(True)
                db.commit()

        # 4. Delete physical file from disk
        if storage_path:
            self.storage.delete_file(storage_path)

        return {"message": "Resume successfully deleted", "resume_id": resume_id}

    def get_download_response(self, resume: Resume) -> FileResponse:
        """
        Create an authenticated FileResponse streaming the resume file with safe headers.
        """
        try:
            abs_path = self.storage.get_absolute_path(resume.storage_path)
        except Exception:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Resume file path is invalid or missing."
            )

        if not abs_path.is_file():
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Resume file does not exist on storage disk."
            )

        # Ensure safe Content-Disposition filename
        safe_display_name = resume.original_filename or f"resume{resume.file_extension}"
        safe_ascii_name = re.sub(r'[^\w\.-]', '_', safe_display_name)

        return FileResponse(
            path=str(abs_path),
            media_type=resume.mime_type or "application/pdf",
            filename=safe_ascii_name,
            content_disposition_type="attachment",
            headers={
                "Cache-Control": "private, no-cache, no-store, must-revalidate",
                "Pragma": "no-cache",
                "Expires": "0",
            }
        )

    def format_resume_response(self, resume: Resume) -> ResumeResponse:
        """Format Resume model to ResumeResponse schema."""
        return ResumeResponse(
            id=resume.id,
            user_id=resume.user_id,
            original_filename=resume.original_filename,
            file_name=resume.original_filename,
            file_size=resume.file_size or 0,
            mime_type=resume.mime_type or "application/pdf",
            file_extension=resume.file_extension or ".pdf",
            is_default=resume.is_default,
            is_primary=resume.is_default,
            created_at=resume.uploaded_at,
            updated_at=resume.updated_at,
        )

    def format_resume_summary(self, resume: Resume) -> ResumeSummary:
        """Format Resume model to compact ResumeSummary schema."""
        return ResumeSummary(
            id=resume.id,
            original_filename=resume.original_filename,
            file_size=resume.file_size or 0,
            mime_type=resume.mime_type or "application/pdf",
            file_extension=resume.file_extension or ".pdf",
            is_default=resume.is_default,
            created_at=resume.uploaded_at,
        )


resume_service = ResumeService()
