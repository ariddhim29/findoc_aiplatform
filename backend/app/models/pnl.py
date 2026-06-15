from sqlalchemy import Column, String, DateTime, Float, ForeignKey
from sqlalchemy.sql import func
from ..core.database import Base


class PnL(Base):
    __tablename__ = "pnl"

    id = Column(String, primary_key=True, index=True)
    document_id = Column(String, ForeignKey("documents.id"), nullable=False)
    period_start = Column(DateTime(timezone=True), nullable=True)
    period_end = Column(DateTime(timezone=True), nullable=True)
    revenue = Column(Float, nullable=True)
    cost_of_goods_sold = Column(Float, nullable=True)
    gross_profit = Column(Float, nullable=True)
    operating_expenses = Column(Float, nullable=True)
    net_profit = Column(Float, nullable=True)
    confidence_score = Column(Float, nullable=True)
    extracted_at = Column(DateTime(timezone=True), server_default=func.now())