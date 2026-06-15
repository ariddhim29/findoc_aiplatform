from sqlalchemy.orm import Session
from ..models.document import Document, DocumentType, ProcessingStatus
from ..models.invoice import Invoice
from ..models.transaction import Transaction
from ..models.pnl import PnL
from ..services.ocr_service import OCRService
from ..services.llm_service import LLMService
from ..services.rag_service import RAGService
from datetime import datetime
import uuid
import logging

logger = logging.getLogger(__name__)


class DocumentProcessor:
    """Orchestrates the full document processing pipeline"""

    def __init__(self, db: Session):
        self.db = db
        self.ocr_service = OCRService()
        self.llm_service = LLMService()
        self.rag_service = RAGService()

    def process_document(self, document_id: str):
        """Process a document through the full pipeline"""
        try:
            document = self.db.query(Document).filter(Document.id == document_id).first()
            if not document:
                logger.error(f"Document {document_id} not found")
                return

            # Mark as in-progress
            document.status = ProcessingStatus.PROCESSING
            self.db.commit()

            # Step 1: OCR
            logger.info(f"Extracting text from {document_id}")
            text, confidence = self.ocr_service.extract_text_from_pdf(document.file_path)
            if not text:
                document.status = ProcessingStatus.FAILED
                document.error_message = "OCR extraction failed - no text extracted"
                self.db.commit()
                return

            document.raw_text = text

            # Step 2: Classify
            document_type = self.ocr_service.classify_document_type(text)
            document.document_type = DocumentType(document_type)

            # Step 3: LLM extraction
            extracted_data = self._extract_structured_data(document_type, text)

            # Step 4: Store in database
            self._store_extracted_data(document_id, document_type, extracted_data)

            # Step 5: Add to vector store
            self.rag_service.add_document(
                doc_id=document_id,
                text=text,
                metadata={
                    "document_id": document_id,
                    "document_type": document_type,
                    "file_name": document.file_name,
                    "upload_date": document.upload_date.isoformat()
                }
            )

            # Mark as complete
            document.status = ProcessingStatus.COMPLETED
            document.processed_date = datetime.utcnow()
            self.db.commit()
            logger.info(f"Successfully processed document {document_id}")

        except Exception as e:
            logger.error(f"Error processing document {document_id}: {e}")
            document.status = ProcessingStatus.FAILED
            document.error_message = str(e)
            self.db.commit()

    def _extract_structured_data(self, document_type: str, text: str) -> dict:
        """Route to the correct LLM extraction method"""
        if document_type == "invoice":
            return self.llm_service.extract_invoice_data(text)
        elif document_type == "bank_statement":
            return self.llm_service.extract_bank_statement_data(text)
        elif document_type == "pnl_report":
            return self.llm_service.extract_pnl_data(text)
        return {}

    def _store_extracted_data(self, document_id: str, document_type: str, data: dict):
        """Save structured data to the correct database table"""
        if document_type == "invoice" and data:
            invoice = Invoice(
                id=str(uuid.uuid4()),
                document_id=document_id,
                invoice_number=data.get("invoice_number"),
                vendor_name=data.get("vendor_name"),
                invoice_date=self._parse_date(data.get("invoice_date")),
                due_date=self._parse_date(data.get("due_date")),
                gst_number=data.get("gst_number"),
                total_amount=data.get("total_amount"),
                subtotal=data.get("subtotal"),
                tax_amount=data.get("tax_amount"),
                line_items=data.get("line_items"),
                confidence_score=data.get("confidence_score")
            )
            self.db.add(invoice)

        elif document_type == "bank_statement" and data:
            account_number = data.get("account_number")
            for tx in data.get("transactions", []):
                transaction = Transaction(
                    id=str(uuid.uuid4()),
                    document_id=document_id,
                    account_number=account_number,
                    transaction_date=self._parse_date(tx.get("date")),
                    description=tx.get("description"),
                    debit_amount=tx.get("debit_amount"),
                    credit_amount=tx.get("credit_amount"),
                    balance=tx.get("balance")
                )
                self.db.add(transaction)

        elif document_type == "pnl_report" and data:
            pnl = PnL(
                id=str(uuid.uuid4()),
                document_id=document_id,
                period_start=self._parse_date(data.get("period_start")),
                period_end=self._parse_date(data.get("period_end")),
                revenue=data.get("revenue"),
                cost_of_goods_sold=data.get("cost_of_goods_sold"),
                gross_profit=data.get("gross_profit"),
                operating_expenses=data.get("operating_expenses"),
                net_profit=data.get("net_profit"),
                confidence_score=data.get("confidence_score")
            )
            self.db.add(pnl)

        self.db.commit()

    def _parse_date(self, date_str: str) -> datetime:
        """Safely parse an ISO date string to a datetime object"""
        if not date_str:
            return None
        try:
            return datetime.fromisoformat(date_str)
        except Exception:
            return None