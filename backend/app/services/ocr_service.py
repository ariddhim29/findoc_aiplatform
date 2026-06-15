import pdfplumber
import fitz  # PyMuPDF
from PIL import Image
import pytesseract
import io
from typing import Tuple
from ..core.config import settings
import logging

logger = logging.getLogger(__name__)

class OCRService:
    """Document OCR service with multi-engine fallback"""

    def __init__(self):
        self.upload_dir = settings.UPLOAD_DIR

    def extract_text_from_pdf(self, file_path: str) -> Tuple[str, float]:
        """
        Extract text from PDF using multiple strategies with fallback.
        Returns (extracted_text, confidence_score)
        """
        # Strategy 1: pdfplumber (best for text-based PDFs)
        text, confidence = self._extract_with_pdfplumber(file_path)
        if text and len(text.strip()) > 100:
            logger.info(f"Extracted text using pdfplumber: {len(text)} chars")
            return text, confidence

        # Strategy 2: PyMuPDF (good for mixed content)
        text, confidence = self._extract_with_pymupdf(file_path)
        if text and len(text.strip()) > 100:
            logger.info(f"Extracted text using PyMuPDF: {len(text)} chars")
            return text, confidence

        # Strategy 3: Tesseract OCR (for image-based PDFs)
        text, confidence = self._extract_with_tesseract(file_path)
        if text and len(text.strip()) > 50:
            logger.info(f"Extracted text using Tesseract OCR: {len(text)} chars")
            return text, confidence

        logger.warning("All OCR strategies failed or produced minimal output")
        return "", 0.0

    def _extract_with_pdfplumber(self, file_path: str) -> Tuple[str, float]:
        """Extract text using pdfplumber"""
        try:
            text = ""
            with pdfplumber.open(file_path) as pdf:
                for page in pdf.pages:
                    page_text = page.extract_text()
                    if page_text:
                        text += page_text + "\n"
            confidence = 0.9 if text else 0.0
            return text, confidence
        except Exception as e:
            logger.error(f"pdfplumber extraction failed: {e}")
            return "", 0.0

    def _extract_with_pymupdf(self, file_path: str) -> Tuple[str, float]:
        """Extract text using PyMuPDF"""
        try:
            doc = fitz.open(file_path)
            text = ""
            for page in doc:
                text += page.get_text()
            doc.close()
            confidence = 0.85 if text else 0.0
            return text, confidence
        except Exception as e:
            logger.error(f"PyMuPDF extraction failed: {e}")
            return "", 0.0

    def _extract_with_tesseract(self, file_path: str) -> Tuple[str, float]:
        """Extract text using Tesseract OCR on PDF pages rendered as images"""
        try:
            doc = fitz.open(file_path)
            text = ""
            for page in doc:
                pix = page.get_pixmap()
                img_data = pix.tobytes("png")
                image = Image.open(io.BytesIO(img_data))
                page_text = pytesseract.image_to_string(image)
                text += page_text + "\n"
            doc.close()
            confidence = 0.7 if text else 0.0
            return text, confidence
        except Exception as e:
            logger.error(f"Tesseract OCR failed: {e}")
            return "", 0.0

    def classify_document_type(self, text: str) -> str:
        """
        Classify document type based on extracted text using keyword matching.
        """
        text_lower = text.lower()

        invoice_keywords = ["invoice", "bill", "due date", "total due", "amount due", "gst"]
        if any(keyword in text_lower for keyword in invoice_keywords):
            return "invoice"

        bank_keywords = ["bank statement", "account number", "transaction", "debit", "credit", "balance"]
        if any(keyword in text_lower for keyword in bank_keywords):
            return "bank_statement"

        pnl_keywords = ["profit and loss", "revenue", "gross profit", "operating expenses", "net profit"]
        if any(keyword in text_lower for keyword in pnl_keywords):
            return "pnl_report"

        gst_keywords = ["gst return", "gst filing", "gstr", "tax period"]
        if any(keyword in text_lower for keyword in gst_keywords):
            return "gst_filing"

        return "unknown"