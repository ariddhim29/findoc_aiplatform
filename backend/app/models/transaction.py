from sqlalchemy import Column, String, Float, DateTime, ForeignKey
from sqlalchemy.orm import relationship
from ..core.database import Base
from datetime import datetime
from sqlalchemy.sql import func


class Transaction(Base):
    __tablename__ = "transactions"

    id = Column(String, primary_key=True)
    document_id = Column(String, ForeignKey("documents.id"), nullable=False)
    account_number = Column(String, nullable=True)
    transaction_date = Column(DateTime(timezone=True), nullable=True)
    description = Column(String, nullable=True)
    debit_amount = Column(Float, nullable=True)
    credit_amount = Column(Float, nullable=True)
    balance = Column(Float, nullable=True)
    extracted_at = Column(DateTime(timezone=True), server_default=func.now())
