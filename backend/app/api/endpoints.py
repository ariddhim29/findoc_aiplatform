from fastapi import APIRouter, Depends, UploadFile, File, HTTPException, BackgroundTasks
from sqlalchemy.orm import Session
from ..core.database import get_db
from ..models.document import Document, ProcessingStatus
from ..api.schemas import (
    DocumentUploadResponse, DocumentResponse, InvoiceResponse,
    TransactionResponse, PnLResponse, QueryRequest, QueryResponse, SummaryResponse
)
from ..api.processing import DocumentProcessor
from ..services.rag_service import RAGService
from ..core.config import settings
import uuid
import os
import shutil
from typing import List

router = APIRouter()
rag_service = RAGService()


@router.post("/upload", response_model=DocumentUploadResponse)
async def upload_document(
    file: UploadFile = File(...),
    db: Session = Depends(get_db)
):
    """Upload a financial document"""
    if not file.filename.endswith('.pdf'):
        raise HTTPException(status_code=400, detail="Only PDF files are supported")

    doc_id = str(uuid.uuid4())
    upload_dir = settings.UPLOAD_DIR
    os.makedirs(upload_dir, exist_ok=True)
    file_path = os.path.join(upload_dir, f"{doc_id}_{file.filename}")

    try:
        with open(file_path, "wb") as buffer:
            shutil.copyfileobj(file.file, buffer)
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to save file: {str(e)}")

    document = Document(
        id=doc_id,
        file_name=file.filename,
        file_path=file_path,
        status=ProcessingStatus.PENDING
    )
    db.add(document)
    db.commit()

    return DocumentUploadResponse(
        document_id=doc_id,
        file_name=file.filename,
        status="pending",
        message="Document uploaded. Use /process endpoint to start extraction."
    )


@router.post("/process/{doc_id}")
async def process_document(
    doc_id: str,
    background_tasks: BackgroundTasks,
    db: Session = Depends(get_db)
):
    """Trigger extraction pipeline for a document"""
    document = db.query(Document).filter(Document.id == doc_id).first()
    if not document:
        raise HTTPException(status_code=404, detail="Document not found")

    if document.status == ProcessingStatus.PROCESSING:
        return {"message": "Document is already being processed"}
    if document.status == ProcessingStatus.COMPLETED:
        return {"message": "Document has already been processed"}

    processor = DocumentProcessor(db)
    background_tasks.add_task(processor.process_document, doc_id)
    return {"message": f"Processing started for document {doc_id}"}


@router.get("/status/{doc_id}")
async def get_document_status(doc_id: str, db: Session = Depends(get_db)):
    """Check processing status of a document"""
    document = db.query(Document).filter(Document.id == doc_id).first()
    if not document:
        raise HTTPException(status_code=404, detail="Document not found")
    return {
        "document_id": document.id,
        "file_name": document.file_name,
        "status": document.status.value,
        "document_type": document.document_type.value,
        "upload_date": document.upload_date,
        "processed_date": document.processed_date,
        "error_message": document.error_message
    }


@router.get("/documents", response_model=List[DocumentResponse])
async def list_documents(skip: int = 0, limit: int = 100, db: Session = Depends(get_db)):
    """List all ingested documents with metadata"""
    documents = db.query(Document).offset(skip).limit(limit).all()
    return documents


@router.get("/documents/{doc_id}")
async def get_document_data(doc_id: str, db: Session = Depends(get_db)):
    """Retrieve structured extracted data for a document"""
    document = db.query(Document).filter(Document.id == doc_id).first()
    if not document:
        raise HTTPException(status_code=404, detail="Document not found")

    result = {"document": DocumentResponse.from_orm(document), "extracted_data": {}}

    if document.document_type.value == "invoice":
        from ..models.invoice import Invoice
        invoice = db.query(Invoice).filter(Invoice.document_id == doc_id).first()
        if invoice:
            result["extracted_data"] = InvoiceResponse.from_orm(invoice)

    elif document.document_type.value == "bank_statement":
        from ..models.transaction import Transaction
        transactions = db.query(Transaction).filter(Transaction.document_id == doc_id).all()
        result["extracted_data"] = [TransactionResponse.from_orm(tx) for tx in transactions]

    elif document.document_type.value == "pnl_report":
        from ..models.pnl import PnL
        pnl = db.query(PnL).filter(PnL.document_id == doc_id).first()
        if pnl:
            result["extracted_data"] = PnLResponse.from_orm(pnl)

    return result


@router.post("/query", response_model=QueryResponse)
async def query_documents(request: QueryRequest):
    """Natural language Q&A over ingested documents"""
    chunks = rag_service.query(request.query, n_results=request.n_results)
    if not chunks:
        return QueryResponse(answer="No relevant information found in the documents.", sources=[])

    answer = rag_service.generate_answer(request.query, chunks)
    sources = [
        {
            "text": chunk["text"][:200] + "...",
            "metadata": chunk["metadata"],
            "relevance": 1 - chunk.get("distance", 0)
        }
        for chunk in chunks
    ]
    return QueryResponse(answer=answer, sources=sources)


@router.get("/summary", response_model=SummaryResponse)
async def get_summary(db: Session = Depends(get_db)):
    """Aggregate financial summary across all documents"""
    from ..models.invoice import Invoice
    from ..models.transaction import Transaction

    total_documents = db.query(Document).count()
    invoices = db.query(Invoice).all()
    total_invoices = len(invoices)
    total_invoice_amount = sum(inv.total_amount or 0 for inv in invoices)
    total_transactions = db.query(Transaction).count()

    documents_by_type = {}
    for doc_type in ["invoice", "bank_statement", "pnl_report", "gst_filing", "unknown"]:
        count = db.query(Document).filter(Document.document_type == doc_type).count()
        documents_by_type[doc_type] = count

    return SummaryResponse(
        total_documents=total_documents,
        total_invoices=total_invoices,
        total_invoice_amount=total_invoice_amount,
        total_transactions=total_transactions,
        documents_by_type=documents_by_type
    )