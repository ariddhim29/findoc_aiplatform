from openai import OpenAI
from anthropic import Anthropic
from typing import Dict, Any
from ..core.config import settings
import json
import logging

logger = logging.getLogger(__name__)


class LLMService:
    """LLM service for structured data extraction from financial documents"""

    def __init__(self):
        self.openai_client = OpenAI(api_key=settings.OPENAI_API_KEY)
       # self.anthropic_client = Anthropic(api_key=settings.ANTHROPIC_API_KEY)

    def extract_invoice_data(self, text: str) -> Dict[str, Any]:
        """Extract structured invoice data using LLM"""
        prompt = f"""
Extract the following information from this invoice text. Return ONLY a valid JSON object:
{{
    "invoice_number": "string or null",
    "vendor_name": "string or null",
    "invoice_date": "YYYY-MM-DD or null",
    "due_date": "YYYY-MM-DD or null",
    "gst_number": "string or null",
    "total_amount": number or null,
    "subtotal": number or null,
    "tax_amount": number or null,
    "line_items": [{{"description": "string", "quantity": number, "unit_price": number, "amount": number}}] or null,
    "confidence_score": number between 0 and 1
}}

Invoice text:
{text[:8000]}
"""
        try:
            response = self.openai_client.chat.completions.create(
                model="gpt-3.5-turbo",
                messages=[
                    {"role": "system", "content": "You are a financial document extraction expert. Always return valid JSON."},
                    {"role": "user", "content": prompt}
                ],
                temperature=0.1,
                response_format={"type": "json_object"}
            )
            result = json.loads(response.choices[0].message.content)
            logger.info(f"Extracted invoice data with confidence: {result.get('confidence_score', 0)}")
            return result
        except Exception as e:
            logger.error(f"LLM invoice extraction failed: {e}")
            return {"confidence_score": 0.0}

    def extract_bank_statement_data(self, text: str) -> Dict[str, Any]:
        """Extract structured bank statement data using LLM"""
        prompt = f"""
Extract the following information from this bank statement text. Return ONLY a valid JSON object:
{{
    "account_number": "string or null",
    "transactions": [
        {{
            "date": "YYYY-MM-DD",
            "description": "string",
            "debit_amount": number or null,
            "credit_amount": number or null,
            "balance": number or null
        }}
    ],
    "confidence_score": number between 0 and 1
}}

Bank statement text:
{text[:8000]}
"""
        try:
            response = self.openai_client.chat.completions.create(
                model="gpt-3.5-turbo",
                messages=[
                    {"role": "system", "content": "You are a financial document extraction expert. Always return valid JSON."},
                    {"role": "user", "content": prompt}
                ],
                temperature=0.1,
                response_format={"type": "json_object"}
            )
            result = json.loads(response.choices[0].message.content)
            logger.info(f"Extracted bank statement data with confidence: {result.get('confidence_score', 0)}")
            return result
        except Exception as e:
            logger.error(f"LLM bank statement extraction failed: {e}")
            return {"confidence_score": 0.0}

    def extract_pnl_data(self, text: str) -> Dict[str, Any]:
        """Extract structured P&L data using LLM"""
        prompt = f"""
Extract the following information from this Profit & Loss statement text. Return ONLY a valid JSON object:
{{
    "period_start": "YYYY-MM-DD or null",
    "period_end": "YYYY-MM-DD or null",
    "revenue": number or null,
    "cost_of_goods_sold": number or null,
    "gross_profit": number or null,
    "operating_expenses": number or null,
    "net_profit": number or null,
    "confidence_score": number between 0 and 1
}}

P&L text:
{text[:8000]}
"""
        try:
            response = self.openai_client.chat.completions.create(
                model="gpt-3.5-turbo",
                messages=[
                    {"role": "system", "content": "You are a financial document extraction expert. Always return valid JSON."},
                    {"role": "user", "content": prompt}
                ],
                temperature=0.1,
                response_format={"type": "json_object"}
            )
            result = json.loads(response.choices[0].message.content)
            logger.info(f"Extracted P&L data with confidence: {result.get('confidence_score', 0)}")
            return result
        except Exception as e:
            logger.error(f"LLM P&L extraction failed: {e}")
            return {"confidence_score": 0.0}