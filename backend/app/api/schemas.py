from pydantic import BaseModel, Field
from typing import Optional, List, Dict, Any
from datetime import datetime


class DocumentUploadResponse(BaseModel):
    document_id: str
    file_name: str
    status: str
    message: str


class DocumentResponse(BaseModel):
    id: str
    file_name: str
    document_type: str
    status: str
    upload_date: datetime
    processed_date: Optional[datetime]
    error_message: Optional[str]

    class Config:
        from_attributes = True


class InvoiceResponse(BaseModel):
    id: str
    document_id: str
    invoice_number: Optional[str]
    vendor_name: Optional[str]
    invoice_date: Optional[datetime]
    due_date: Optional[datetime]
    gst_number: Optional[str]
    total_amount: Optional[float]
    subtotal: Optional[float]
    tax_amount: Optional[float]
    line_items: Optional[List[Dict[str, Any]]]
    confidence_score: Optional[float]

    class Config:
        from_attributes = True


class TransactionResponse(BaseModel):
    id: str
    document_id: str
    account_number: Optional[str]
    transaction_date: Optional[datetime]
    description: Optional[str]
    debit_amount: Optional[float]
    credit_amount: Optional[float]
    balance: Optional[float]

    class Config:
        from_attributes = True


class PnLResponse(BaseModel):
    id: str
    document_id: str
    period_start: Optional[datetime]
    period_end: Optional[datetime]
    revenue: Optional[float]
    cost_of_goods_sold: Optional[float]
    gross_profit: Optional[float]
    operating_expenses: Optional[float]
    net_profit: Optional[float]
    confidence_score: Optional[float]

    class Config:
        from_attributes = True


class QueryRequest(BaseModel):
    query: str = Field(..., description="Natural language query about the documents")
    n_results: int = Field(default=5, description="Number of relevant chunks to retrieve")


class QueryResponse(BaseModel):
    answer: str
    sources: List[Dict[str, Any]]


class SummaryResponse(BaseModel):
    total_documents: int
    total_invoices: int
    total_invoice_amount: float
    total_transactions: int
    documents_by_type: Dict[str, int]