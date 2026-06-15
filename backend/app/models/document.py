from sqlalchemy import Column, String, DateTime, Enum, Text
from sqlalchemy.sql import func
from ..core.database import Base
import enum


class DocumentType(str, enum.Enum):
    INVOICE = "invoice"
    BANK_STATEMENT = "bank_statement"
    PNL_REPORT = "pnl_report"
    GST_FILING = "gst_filing"
    UNKNOWN = "unknown"


class ProcessingStatus(str, enum.Enum):
    PENDING = "pending"
    PROCESSING = "processing"
    COMPLETED = "completed"
    FAILED = "failed"


class Document(Base):
    __tablename__ = "documents"

    id = Column(String, primary_key=True, index=True)
    file_name = Column(String, nullable=False)
    file_path = Column(String, nullable=False)
    document_type = Column(Enum(DocumentType), default=DocumentType.UNKNOWN)
    status = Column(Enum(ProcessingStatus), default=ProcessingStatus.PENDING)
    upload_date = Column(DateTime(timezone=True), server_default=func.now())
    processed_date = Column(DateTime(timezone=True), nullable=True)
    error_message = Column(Text, nullable=True)
    raw_text = Column(Text, nullable=True)