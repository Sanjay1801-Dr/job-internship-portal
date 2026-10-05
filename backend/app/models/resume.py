from datetime import datetime
from typing import List, Optional, TYPE_CHECKING
from sqlalchemy import String, Boolean, Integer, DateTime, ForeignKey, Index, func
from sqlalchemy.orm import Mapped, mapped_column, relationship, synonym
from app.database.base import Base

if TYPE_CHECKING:
    from app.models.user import User
    from app.models.application import Application


class Resume(Base):
    """
    Candidate resume metadata entity.
    Stores safe file metadata, original filename, storage path, and default status.
    Physical binaries are securely stored in filesystem/object storage outside public roots.
    """
    __tablename__ = "resumes"
    __table_args__ = (
        Index("ix_resumes_user_uploaded_at", "user_id", "uploaded_at"),
    )

    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    user_id: Mapped[int] = mapped_column(
        ForeignKey("users.id", ondelete="CASCADE"),
        nullable=False,
        index=True
    )

    # Filenames & Storage
    original_filename: Mapped[str] = mapped_column(String(255), nullable=False)
    file_name: Mapped[str] = mapped_column(String(255), nullable=False)  # Backward compatibility

    stored_filename: Mapped[str] = mapped_column(String(255), nullable=False)
    storage_path: Mapped[str] = mapped_column(String(1024), nullable=False)
    file_url: Mapped[str] = mapped_column(String(1024), nullable=False)  # Backward compatibility

    # File attributes & Validation
    file_size: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
    mime_type: Mapped[str] = mapped_column(String(100), nullable=False, default="application/pdf")
    file_type: Mapped[str] = mapped_column(String(100), nullable=False, default="application/pdf")  # Backward compatibility
    file_extension: Mapped[str] = mapped_column(String(20), nullable=False, default=".pdf")

    # Default flag
    is_default: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False, index=True)
    is_primary: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)  # Backward compatibility

    # Timestamps
    uploaded_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        nullable=False,
        index=True
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        onupdate=func.now(),
        nullable=False
    )

    # Synonym for created_at
    created_at = synonym("uploaded_at")

    # Relationships
    user: Mapped["User"] = relationship("User", back_populates="resumes")
    applications: Mapped[List["Application"]] = relationship("Application", back_populates="resume")

    def __init__(self, **kwargs):
        # Synchronization between Phase 10 fields and Phase 2 legacy fields
        orig_name = kwargs.get("original_filename") or kwargs.get("file_name") or "resume.pdf"
        kwargs["original_filename"] = orig_name
        kwargs["file_name"] = orig_name

        m_type = kwargs.get("mime_type") or kwargs.get("file_type") or "application/pdf"
        kwargs["mime_type"] = m_type
        kwargs["file_type"] = m_type

        default_flag = kwargs.get("is_default") if "is_default" in kwargs else kwargs.get("is_primary", False)
        kwargs["is_default"] = default_flag
        kwargs["is_primary"] = default_flag

        s_path = kwargs.get("storage_path") or kwargs.get("file_url") or ""
        kwargs["storage_path"] = s_path
        kwargs["file_url"] = s_path

        kwargs.setdefault("stored_filename", kwargs.get("stored_filename") or orig_name)
        kwargs.setdefault("file_size", 0)

        # Infer extension if not provided
        if "file_extension" not in kwargs:
            ext = ".pdf"
            if "." in orig_name:
                ext = "." + orig_name.rsplit(".", 1)[-1].lower()
            kwargs["file_extension"] = ext

        super().__init__(**kwargs)

    def set_as_default(self, is_default: bool = True):
        self.is_default = is_default
        self.is_primary = is_default

    def __repr__(self) -> str:
        return f"<Resume id={self.id} user_id={self.user_id} original_filename='{self.original_filename}' is_default={self.is_default}>"
