# Financial Document AI Platform
## Developer Training Guide — Build It Yourself

**Audience:** Fresh college graduate with basic Python knowledge  
**Goal:** Build this entire platform from scratch, one step at a time  
**Time Estimate:** 3–5 days working at a comfortable pace  

> **How to use this guide:** Read each section completely before you write any code. Every concept is explained in plain English first. You will type all the code yourself — that is how you learn. Do not copy-paste blindly; try to understand each line.

---

## Table of Contents

1. [What You Are Building](#1-what-you-are-building)
2. [Concepts You Must Understand First](#2-concepts-you-must-understand-first)
3. [Install Everything You Need](#3-install-everything-you-need)
4. [Create the Project Skeleton](#4-create-the-project-skeleton)
5. [Module 1 — Configuration & Environment Variables](#5-module-1--configuration--environment-variables)
6. [Module 2 — Database Layer (Models)](#6-module-2--database-layer-models)
7. [Module 3 — OCR Service (Reading PDFs)](#7-module-3--ocr-service-reading-pdfs)
8. [Module 4 — LLM Service (AI Data Extraction)](#8-module-4--llm-service-ai-data-extraction)
9. [Module 5 — RAG Service (Search & Answer)](#9-module-5--rag-service-search--answer)
10. [Module 6 — API Schemas (Data Shapes)](#10-module-6--api-schemas-data-shapes)
11. [Module 7 — Document Processing Pipeline](#11-module-7--document-processing-pipeline)
12. [Module 8 — API Endpoints](#12-module-8--api-endpoints)
13. [Module 9 — FastAPI Main Application](#13-module-9--fastapi-main-application)
14. [Module 10 — Streamlit Frontend](#14-module-10--streamlit-frontend)
15. [Module 11 — Database Schema (SQL)](#15-module-11--database-schema-sql)
16. [Module 12 — Docker Setup](#16-module-12--docker-setup)
17. [Running the Full Application](#17-running-the-full-application)
18. [Testing Your Application](#18-testing-your-application)
19. [Troubleshooting Common Errors](#19-troubleshooting-common-errors)
20. [What You Learned & What to Study Next](#20-what-you-learned--what-to-study-next)

---

## 1. What You Are Building

You are building a **web application** that helps businesses manage their financial documents using AI.

### The Problem It Solves

Companies receive hundreds of invoices, bank statements, and financial reports every month. Reading and filing them manually is slow and error-prone. This platform automates that work.

### What the App Does

1. A user uploads a PDF financial document (invoice, bank statement, P&L report)
2. The app extracts text from the PDF automatically
3. AI reads the text and pulls out key information (vendor name, total amount, dates, etc.)
4. The extracted data is saved in a database
5. The user can ask questions like *"What is the total I owe vendor ABC?"* in plain English
6. The AI searches through all documents and gives a direct answer

### The Architecture (Big Picture)

```
 ┌──────────────────────────────────┐
 │   Streamlit Frontend (Browser)   │
 │   - Upload page                  │
 │   - Document list page           │
 │   - Q&A chat page                │
 │   - Summary dashboard            │
 └────────────┬─────────────────────┘
              │  HTTP requests (JSON)
 ┌────────────▼─────────────────────┐
 │   FastAPI Backend (Port 8000)    │
 │   - Receives files               │
 │   - Runs OCR                     │
 │   - Calls AI services            │
 │   - Reads/writes database        │
 └────┬──────────────┬──────────────┘
      │              │
 ┌────▼────┐   ┌─────▼──────────────┐
 │PostgreSQL│  │ ChromaDB Vector DB  │
 │structured│  │ for semantic search │
 │  data   │   └─────────────────────┘
 └─────────┘
```

Think of it like a restaurant:
- **Streamlit** is the dining room — what the customer sees
- **FastAPI** is the kitchen — processes all the orders
- **PostgreSQL** is the pantry — stores all the structured data
- **ChromaDB** is a special index that lets you search by meaning, not just exact words
- **OpenAI GPT-4** is the expert chef — understands the documents and extracts meaning

---

## 2. Concepts You Must Understand First

Before writing code, read these short explanations. They will make the code make sense.

### 2.1 What is a REST API?

An API (Application Programming Interface) is a way for two programs to talk to each other.

A **REST API** works over the internet using simple verbs:
- `GET` — Fetch data ("give me a list of documents")
- `POST` — Send data ("here is a new document to upload")
- `PUT` — Update data ("change this document's status")
- `DELETE` — Remove data ("delete this document")

Each action goes to a URL called an **endpoint**. For example:
- `GET http://localhost:8000/api/documents` → returns a list of all documents
- `POST http://localhost:8000/api/upload` → accepts a file upload

The server responds with **JSON** (JavaScript Object Notation), which looks like a Python dictionary:
```json
{
  "document_id": "abc-123",
  "file_name": "invoice.pdf",
  "status": "pending"
}
```

### 2.2 What is a Virtual Environment?

Python projects use many third-party libraries. Different projects might need different versions of the same library. A **virtual environment** is an isolated folder that contains exactly the libraries your project needs, so they don't conflict with other projects.

Think of it like each project having its own toolbox, instead of sharing one big toolbox with everyone.

### 2.3 What is an ORM?

An **ORM** (Object-Relational Mapper) lets you work with a database using Python classes instead of raw SQL queries.

Instead of writing:
```sql
SELECT * FROM documents WHERE id = 'abc-123';
```

You write:
```python
document = db.query(Document).filter(Document.id == 'abc-123').first()
```

The ORM translates your Python code into SQL for you. We use **SQLAlchemy** as our ORM.

### 2.4 What is OCR?

**OCR** (Optical Character Recognition) is software that reads text from images or PDF files.

A PDF can contain two types of content:
- **Text-based PDF** — The text is stored as characters. Easy to extract.
- **Image-based PDF** — The text is actually a photo. OCR "reads" the pixels to recognize letters.

We use three OCR engines in a chain, trying the fastest first:
1. **pdfplumber** — Works great on text-based PDFs
2. **PyMuPDF** — Works on mixed PDFs
3. **Tesseract** — An open-source OCR engine for image-based PDFs (slowest, last resort)

### 2.5 What is an LLM?

An **LLM** (Large Language Model) is an AI model trained on massive amounts of text. GPT-4 from OpenAI is one. You send it a prompt (a text instruction) and it sends back a response.

We use GPT-4 to read the raw text from a PDF and return a structured JSON object with the data fields we care about.

### 2.6 What is RAG?

**RAG** (Retrieval-Augmented Generation) is a technique to make an AI answer questions about specific documents it has never seen before.

The steps are:
1. **Chunk** — Split each document into small overlapping pieces (chunks of ~500 words)
2. **Embed** — Convert each chunk into a list of numbers called a **vector**. Chunks with similar meaning will have vectors that are "close" in space.
3. **Store** — Save the vectors in a vector database (ChromaDB)
4. **Retrieve** — When a user asks a question, convert the question to a vector too, then find the closest chunks
5. **Generate** — Feed those relevant chunks to GPT-4 and ask it to answer the question

This is how the app can answer *"What did we pay in taxes?"* even though GPT-4 never saw your specific invoice.

### 2.7 What is Docker?

**Docker** packages an application and all its dependencies into a single unit called a **container**. The container runs exactly the same on any machine.

**Docker Compose** manages multiple containers at once. Our app needs 3 containers:
- One for PostgreSQL (the database)
- One for the FastAPI backend
- One for the Streamlit frontend

---

## 3. Install Everything You Need

Follow these steps exactly, in order.

### Step 3.1 — Install Python 3.9+

1. Go to https://www.python.org/downloads/
2. Download Python 3.11 (latest stable)
3. During installation on Windows, **check "Add Python to PATH"**
4. On Mac, you may also install via Homebrew: `brew install python@3.11`

Verify:
```bash
python3 --version
# Expected: Python 3.11.x
```

### Step 3.2 — Install Git

1. Go to https://git-scm.com/downloads
2. Download and install for your operating system
3. Accept all defaults during installation

Verify:
```bash
git --version
# Expected: git version 2.x.x
```

### Step 3.3 — Install Docker Desktop

1. Go to https://www.docker.com/products/docker-desktop/
2. Download Docker Desktop for your operating system
3. Install and **start Docker Desktop** (it runs as a background app — look for the whale icon)

Verify:
```bash
docker --version
# Expected: Docker version 24.x.x

docker compose version
# Expected: Docker Compose version v2.x.x
```

### Step 3.4 — Install VS Code (Recommended Editor)

1. Go to https://code.visualstudio.com/
2. Download and install
3. Open VS Code and install these extensions (click the square icon on the left sidebar):
   - **Python** (by Microsoft)
   - **Pylance** (by Microsoft)
   - **Docker** (by Microsoft)

### Step 3.5 — Get Your OpenAI API Key

1. Create an account at https://platform.openai.com/signup
2. Add a payment method and load at least $10 in credits (for testing)
3. Go to https://platform.openai.com/api-keys
4. Click **Create new secret key**
5. Copy the key — it starts with `sk-`. **Save it somewhere safe. You can only see it once.**

> **Cost Note:** GPT-4 costs roughly $0.03 per 1,000 tokens (~750 words). Processing a few test documents costs less than $1.

---

## 4. Create the Project Skeleton

You will create all folders and empty files first, then fill them in one by one. This is good engineering practice — decide the structure before writing logic.

### Step 4.1 — Create the Main Folder

Open your terminal (Terminal on Mac/Linux, Command Prompt or PowerShell on Windows).

```bash
cd ~
mkdir RiddhimaInternship
cd RiddhimaInternship
mkdir financial-doc-ai-platform
cd financial-doc-ai-platform
```

### Step 4.2 — Create All Sub-Folders

```bash
mkdir -p backend/app/api
mkdir -p backend/app/core
mkdir -p backend/app/models
mkdir -p backend/app/services
mkdir -p backend/uploads
mkdir -p backend/chroma_db
mkdir frontend
mkdir database
mkdir docs
```

> **What is `-p`?** The `-p` flag tells `mkdir` to create all parent directories too. `mkdir -p backend/app/api` creates `backend/`, then `backend/app/`, then `backend/app/api/` in one command.

### Step 4.3 — Create All Empty Python Files

Python requires a special file called `__init__.py` in every folder that you want to import as a Python package.

```bash
# Package init files
touch backend/app/__init__.py
touch backend/app/api/__init__.py
touch backend/app/core/__init__.py
touch backend/app/models/__init__.py
touch backend/app/services/__init__.py

# Backend source files
touch backend/app/main.py
touch backend/app/api/endpoints.py
touch backend/app/api/schemas.py
touch backend/app/api/processing.py
touch backend/app/core/config.py
touch backend/app/core/database.py
touch backend/app/models/document.py
touch backend/app/models/invoice.py
touch backend/app/models/transaction.py
touch backend/app/models/pnl.py
touch backend/app/services/ocr_service.py
touch backend/app/services/llm_service.py
touch backend/app/services/rag_service.py

# Frontend, database, Docker, and root files
touch frontend/app.py
touch frontend/requirements.txt
touch frontend/Dockerfile
touch database/init.sql
touch backend/Dockerfile
touch docker-compose.yml
touch requirements.txt
touch .env.example
touch .gitignore
```

> **On Windows**, use `type nul > filename` instead of `touch`. For example: `type nul > backend\app\main.py`

### Step 4.4 — Open the Project in VS Code

```bash
code .
```

VS Code will open showing the full folder tree on the left. Your project should look like this:

```
financial-doc-ai-platform/
├── backend/
│   ├── app/
│   │   ├── api/           (endpoints.py, schemas.py, processing.py)
│   │   ├── core/          (config.py, database.py)
│   │   ├── models/        (document.py, invoice.py, transaction.py, pnl.py)
│   │   ├── services/      (ocr_service.py, llm_service.py, rag_service.py)
│   │   └── main.py
│   ├── uploads/
│   └── Dockerfile
├── frontend/
│   ├── app.py
│   ├── requirements.txt
│   └── Dockerfile
├── database/
│   └── init.sql
├── docker-compose.yml
├── requirements.txt
├── .env.example
└── .gitignore
```

### Step 4.5 — Create the Virtual Environment

```bash
python3 -m venv .venv
```

Activate it:
- **Mac/Linux:** `source .venv/bin/activate`
- **Windows:** `.venv\Scripts\activate`

You will see `(.venv)` at the start of your terminal prompt. **Every time you open a new terminal, you must run the activate command again.**

---

## 5. Module 1 — Configuration & Environment Variables

### Why Configuration Files?

Imagine hard-coding your database password directly in Python:
```python
# BAD — never do this
db_password = "mysecretpassword123"
```

If you push this to GitHub, anyone can see your password. Also, the password is different on a production server — you would have to change the code every time you deploy.

The solution is **environment variables** — values stored outside your code in a `.env` file that is never committed to Git.

### Step 5.1 — Write `.gitignore`

Open `.gitignore` and type:

```
# Virtual environment
.venv/
venv/

# Environment variables (NEVER commit this)
.env

# Python cache files
__pycache__/
*.pyc
*.pyo
.pytest_cache/

# macOS system files
.DS_Store

# Upload directory contents
backend/uploads/*
!backend/uploads/.gitkeep

# ChromaDB data
backend/chroma_db/
```

### Step 5.2 — Write `.env.example`

This template **is** committed to Git so teammates know what to configure, but it has no real secrets.

Open `.env.example` and type:

```env
# Database Configuration
DATABASE_URL=postgresql://postgres:password@localhost:5432/financial_docs
POSTGRES_USER=postgres
POSTGRES_PASSWORD=password
POSTGRES_DB=financial_docs

# LLM API Configuration
OPENAI_API_KEY=your_openai_api_key_here
ANTHROPIC_API_KEY=your_anthropic_api_key_here

# Vector Store Configuration
CHROMA_PERSIST_DIRECTORY=./chroma_db
EMBEDDING_MODEL=sentence-transformers/all-MiniLM-L6-v2

# Application Configuration
API_HOST=0.0.0.0
API_PORT=8000
UPLOAD_DIR=./backend/uploads
MAX_FILE_SIZE=10485760

# Streamlit Configuration
STREAMLIT_HOST=localhost
STREAMLIT_PORT=8501
```

### Step 5.3 — Create Your Actual `.env` File

```bash
cp .env.example .env
```

Open `.env` and fill in your real API keys:
```env
OPENAI_API_KEY=sk-your-real-key-here
ANTHROPIC_API_KEY=sk-ant-your-real-key-here
```

### Step 5.4 — Write `requirements.txt`

Open `requirements.txt` and type:

```txt
# FastAPI Backend
fastapi==0.104.1
uvicorn[standard]==0.24.0
pydantic==2.5.0
pydantic-settings==2.1.0

# Database
sqlalchemy==2.0.23
psycopg2-binary==2.9.9
alembic==1.13.0

# Document Processing
pdfplumber==0.10.3
PyMuPDF==1.23.8
python-multipart==0.0.6

# OCR
pytesseract==0.3.10
Pillow==10.1.0

# LLM & AI
openai==1.6.1
anthropic==0.8.0
langchain==0.1.0
langchain-openai==0.0.2
langchain-anthropic==0.0.1

# Vector Store & Embeddings
chromadb==0.4.18
sentence-transformers==2.7.0

# Utilities
python-dotenv==1.0.0
httpx==0.25.2
aiofiles==23.2.1

# Streamlit Frontend
streamlit==1.28.1
streamlit-chat==0.1.1

# Testing
pytest==7.4.3
pytest-asyncio==0.21.1
```

Install everything:
```bash
pip install -r requirements.txt
```

This takes 5–10 minutes. If any package fails, install it individually: `pip install <package-name>`.

### Step 5.5 — Write `backend/app/core/config.py`

Open the file and type:

```python
from pydantic_settings import BaseSettings
from typing import Optional


class Settings(BaseSettings):
    # Database
    DATABASE_URL: str = "postgresql://postgres:password@localhost:5432/financial_docs"
    POSTGRES_USER: str = "postgres"
    POSTGRES_PASSWORD: str = "password"
    POSTGRES_DB: str = "financial_docs"

    # LLM APIs
    OPENAI_API_KEY: str
    ANTHROPIC_API_KEY: Optional[str] = None

    # Vector Store
    CHROMA_PERSIST_DIRECTORY: str = "./chroma_db"
    EMBEDDING_MODEL: str = "sentence-transformers/all-MiniLM-L6-v2"

    # Application
    API_HOST: str = "0.0.0.0"
    API_PORT: int = 8000
    UPLOAD_DIR: str = "./backend/uploads"
    MAX_FILE_SIZE: int = 10485760  # 10MB

    class Config:
        env_file = ".env"
        case_sensitive = True


settings = Settings()
```

**Line-by-line explanation:**

| Code | Meaning |
|------|---------|
| `class Settings(BaseSettings)` | `BaseSettings` auto-reads values from environment variables and the `.env` file |
| `DATABASE_URL: str = "..."` | Has a default value; used if the env var is not set |
| `OPENAI_API_KEY: str` | **No default** — the app crashes on startup if this is missing |
| `Optional[str] = None` | This setting is optional; defaults to `None` if not set |
| `class Config` | Points `BaseSettings` to the `.env` file |
| `settings = Settings()` | One shared instance imported everywhere else |

---

## 6. Module 2 — Database Layer (Models)

We use **PostgreSQL** as our database and **SQLAlchemy** as the ORM to interact with it from Python. A **model** is a Python class where each attribute corresponds to a column in a database table.

### Step 6.1 — Write `backend/app/core/database.py`

```python
from sqlalchemy import create_engine
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker
from .config import settings

engine = create_engine(settings.DATABASE_URL)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

Base = declarative_base()


def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
```

**Explanation:**

- `create_engine(settings.DATABASE_URL)` — Creates a pool of persistent connections to PostgreSQL.
- `SessionLocal` — A factory that makes new database sessions. Each HTTP request uses its own session so they don't interfere with each other.
- `Base = declarative_base()` — Every model class inherits from this. SQLAlchemy uses it to track all your models.
- `get_db()` — A FastAPI **dependency**. The `yield` keyword creates a generator — code after `yield` (closing the session) runs as cleanup after every request, even on errors.

### Step 6.2 — Write `backend/app/models/document.py`

```python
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
```

**Key concepts:**

- `class DocumentType(str, enum.Enum)` — An **enum** is a fixed set of allowed values. Only values declared here can be stored in this column.
- `__tablename__ = "documents"` — The actual PostgreSQL table name this class maps to.
- `server_default=func.now()` — PostgreSQL sets this column to "right now" automatically on insert.
- `nullable=True/False` — Whether the column can be empty (`NULL`) in the database.

### Step 6.3 — Write `backend/app/models/invoice.py`

```python
from sqlalchemy import Column, String, DateTime, Float, ForeignKey
from sqlalchemy.sql import func
from sqlalchemy.dialects.postgresql import JSON
from ..core.database import Base


class Invoice(Base):
    __tablename__ = "invoices"

    id = Column(String, primary_key=True, index=True)
    document_id = Column(String, ForeignKey("documents.id"), nullable=False)
    invoice_number = Column(String, nullable=True)
    vendor_name = Column(String, nullable=True)
    invoice_date = Column(DateTime(timezone=True), nullable=True)
    due_date = Column(DateTime(timezone=True), nullable=True)
    gst_number = Column(String, nullable=True)
    total_amount = Column(Float, nullable=True)
    subtotal = Column(Float, nullable=True)
    tax_amount = Column(Float, nullable=True)
    line_items = Column(JSON, nullable=True)
    confidence_score = Column(Float, nullable=True)
    extracted_at = Column(DateTime(timezone=True), server_default=func.now())
```

> **Foreign Key:** `ForeignKey("documents.id")` enforces that every invoice must belong to an existing document. You cannot insert an invoice with a `document_id` that doesn't exist in the `documents` table.

### Step 6.4 — Write `backend/app/models/transaction.py`

```python
from sqlalchemy import Column, String, DateTime, Float, ForeignKey
from sqlalchemy.sql import func
from ..core.database import Base


class Transaction(Base):
    __tablename__ = "transactions"

    id = Column(String, primary_key=True, index=True)
    document_id = Column(String, ForeignKey("documents.id"), nullable=False)
    account_number = Column(String, nullable=True)
    transaction_date = Column(DateTime(timezone=True), nullable=True)
    description = Column(String, nullable=True)
    debit_amount = Column(Float, nullable=True)
    credit_amount = Column(Float, nullable=True)
    balance = Column(Float, nullable=True)
    extracted_at = Column(DateTime(timezone=True), server_default=func.now())
```

### Step 6.5 — Write `backend/app/models/pnl.py`

```python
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
```

### Step 6.6 — Update `backend/app/models/__init__.py`

```python
from .document import Document, DocumentType, ProcessingStatus
from .invoice import Invoice
from .transaction import Transaction
from .pnl import PnL
```

This lets you write `from ..models import Document` anywhere in the backend instead of the full path.

---

## 7. Module 3 — OCR Service (Reading PDFs)

### The Concept: Multi-Engine Fallback

Text extraction from PDFs is not always straightforward:
- Some PDFs have embedded text (easy, fast)
- Others are scanned images printed to PDF (hard, slow)

We chain three engines together, trying the fastest first and falling back to slower ones:

1. **pdfplumber** — Best for clean, text-based PDFs
2. **PyMuPDF** — Better for complex layouts and mixed content
3. **Tesseract** — For image-based PDFs; slowest but handles almost anything

### Step 7.1 — Write `backend/app/services/ocr_service.py`

```python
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
```

**Key concepts explained:**

- `Tuple[str, float]` — A **type hint** saying this function returns a pair: a string and a float. Python does not enforce this at runtime, but it documents intent and helps your IDE show errors.
- `try: ... except Exception as e:` — **Error handling.** If the OCR engine crashes (corrupted PDF, missing library), we catch the error, log it, and return empty results instead of crashing the whole app.
- `logger.error(...)` vs `print(...)` — `logging` is better than `print` because it automatically includes timestamps and severity levels, and can be redirected to log files in production.
- `with pdfplumber.open(...) as pdf:` — The `with` statement (context manager) ensures the file is always closed, even if an error occurs inside the block.
- `any(keyword in text_lower for keyword in invoice_keywords)` — A concise way to check if any keyword in the list appears in the text. Equivalent to looping over the list and checking each one.

---

## 8. Module 4 — LLM Service (AI Data Extraction)

### The Concept: Prompt Engineering

An LLM is a text-in, text-out machine. The quality of its output depends entirely on the quality of your **prompt** (the instruction you write).

Key principles for structured extraction:
- Tell the model the exact JSON schema you want back
- Set `temperature=0.1` for low randomness (important for factual tasks)
- Use `response_format={"type": "json_object"}` to guarantee valid JSON output
- Limit the input text to avoid hitting token limits

### Step 8.1 — Write `backend/app/services/llm_service.py`

```python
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
        self.anthropic_client = Anthropic(api_key=settings.ANTHROPIC_API_KEY)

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
                model="gpt-4",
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
                model="gpt-4",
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
                model="gpt-4",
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
```

**Key concepts explained:**

- `text[:8000]` — Slices the first 8,000 characters. GPT-4 has a token limit; very large documents would exceed it and cost more. Financial key data is almost always in the first part of the document.
- `temperature=0.1` — Controls output randomness. 0 = fully deterministic, 1 = creative. We want near-deterministic for data extraction.
- `response_format={"type": "json_object"}` — OpenAI API feature that guarantees the response is valid JSON. Without this, GPT-4 might add conversational text before or after the JSON.
- `json.loads(...)` — Parses the JSON string returned by GPT-4 into a Python dictionary.

---

## 9. Module 5 — RAG Service (Search & Answer)

### The Concept: Vectors and Similarity Search

Every piece of text can be represented as a list of numbers called a **vector** (or **embedding**). The model `all-MiniLM-L6-v2` converts any text to a 384-number vector. Texts with similar meanings produce vectors that are "close" in 384-dimensional space.

ChromaDB stores these vectors and can quickly find the closest ones to a query vector — this is called **approximate nearest neighbor search**.

### Step 9.1 — Write `backend/app/services/rag_service.py`

```python
from chromadb import PersistentClient
from sentence_transformers import SentenceTransformer
from typing import List, Dict, Any
from ..core.config import settings
import logging

logger = logging.getLogger(__name__)


class RAGService:
    """RAG pipeline for document querying with vector store"""

    def __init__(self):
        self.client = PersistentClient(path=settings.CHROMA_PERSIST_DIRECTORY)
        self.embedding_model = SentenceTransformer(settings.EMBEDDING_MODEL)
        self.collection = self.client.get_or_create_collection(
            name="financial_documents",
            metadata={"hnsw:space": "cosine"}
        )

    def add_document(self, doc_id: str, text: str, metadata: Dict[str, Any]):
        """Add document text to vector store"""
        try:
            chunks = self._chunk_text(text, chunk_size=500, overlap=50)
            embeddings = self.embedding_model.encode(chunks).tolist()
            ids = [f"{doc_id}_{i}" for i in range(len(chunks))]
            metadatas = [{**metadata, "chunk_index": i} for i in range(len(chunks))]
            self.collection.add(
                ids=ids,
                embeddings=embeddings,
                documents=chunks,
                metadatas=metadatas
            )
            logger.info(f"Added {len(chunks)} chunks for document {doc_id} to vector store")
        except Exception as e:
            logger.error(f"Failed to add document to vector store: {e}")

    def query(self, query_text: str, n_results: int = 5) -> List[Dict[str, Any]]:
        """Query vector store for relevant document chunks"""
        try:
            query_embedding = self.embedding_model.encode([query_text]).tolist()
            results = self.collection.query(
                query_embeddings=query_embedding,
                n_results=n_results
            )
            formatted_results = []
            if results['documents'] and results['documents'][0]:
                for i, doc in enumerate(results['documents'][0]):
                    formatted_results.append({
                        "text": doc,
                        "metadata": results['metadatas'][0][i] if results['metadatas'] else {},
                        "distance": results['distances'][0][i] if results['distances'] else 0
                    })
            logger.info(f"Retrieved {len(formatted_results)} chunks for query")
            return formatted_results
        except Exception as e:
            logger.error(f"Vector store query failed: {e}")
            return []

    def generate_answer(self, query: str, context_chunks: List[Dict[str, Any]]) -> str:
        """Generate answer using LLM with retrieved context"""
        from openai import OpenAI
        client = OpenAI(api_key=settings.OPENAI_API_KEY)

        context = "\n\n".join([chunk["text"] for chunk in context_chunks])

        prompt = f"""
You are a financial document analysis assistant. Answer the user's question based on the following document context.

Context:
{context}

Question: {query}

Provide a clear, accurate answer based on the context. If the answer is not in the context, say so explicitly.
Include citations by referencing the document IDs from the metadata.
"""
        try:
            response = client.chat.completions.create(
                model="gpt-4",
                messages=[
                    {"role": "system", "content": "You are a helpful financial document analysis assistant."},
                    {"role": "user", "content": prompt}
                ],
                temperature=0.3
            )
            return response.choices[0].message.content
        except Exception as e:
            logger.error(f"Answer generation failed: {e}")
            return "I apologize, but I couldn't generate an answer at this time."

    def _chunk_text(self, text: str, chunk_size: int = 500, overlap: int = 50) -> List[str]:
        """Split text into overlapping chunks by word count"""
        chunks = []
        words = text.split()
        for i in range(0, len(words), chunk_size - overlap):
            chunk = " ".join(words[i:i + chunk_size])
            if chunk.strip():
                chunks.append(chunk)
        return chunks

    def delete_document(self, doc_id: str):
        """Delete all chunks for a document from the vector store"""
        try:
            results = self.collection.get(where={"document_id": doc_id})
            if results and results['ids']:
                self.collection.delete(ids=results['ids'])
                logger.info(f"Deleted document {doc_id} from vector store")
        except Exception as e:
            logger.error(f"Failed to delete document from vector store: {e}")
```

**Key concepts explained:**

- `PersistentClient(path=...)` — ChromaDB saves its data to disk. Restarting the app does not lose your vectors.
- `SentenceTransformer(settings.EMBEDDING_MODEL)` — Downloads and loads the embedding model locally. No API key needed; it runs on your CPU.
- `"hnsw:space": "cosine"` — HNSW is the indexing algorithm. Cosine similarity measures the *angle* between vectors, which works well for text meaning comparison.
- `_chunk_text(chunk_size=500, overlap=50)` — Splits the document into 500-word chunks. The 50-word overlap means adjacent chunks share 50 words, preventing important sentences from being cut at chunk boundaries.
- `{**metadata, "chunk_index": i}` — The `**` spreads the `metadata` dictionary and adds a new key `chunk_index`. This is Python's dictionary unpacking.

### Step 9.2 — Update `backend/app/services/__init__.py`

```python
from .ocr_service import OCRService
from .llm_service import LLMService
from .rag_service import RAGService
```

---

## 10. Module 6 — API Schemas (Data Shapes)

### The Concept: Pydantic Validation

Pydantic schemas serve three purposes:
1. **Validate** incoming request data (reject requests with wrong types or missing fields)
2. **Serialize** outgoing response data (convert SQLAlchemy model objects to JSON-ready dicts)
3. **Document** the API (FastAPI uses these to auto-generate the `/docs` interactive page)

### Step 10.1 — Write `backend/app/api/schemas.py`

```python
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
```

**Key concepts:**

- `Optional[str]` — The field can be a string or `None`. Use this for fields that are not always present.
- `class Config: from_attributes = True` — Allows Pydantic to accept SQLAlchemy model objects as input. Without this, passing an ORM object would fail.
- `Field(..., description="...")` — The `...` (Ellipsis) means the field is **required** with no default. The `description` appears in the `/docs` UI.

### Step 10.2 — Update `backend/app/api/__init__.py`

```python
from .endpoints import router
```

---

## 11. Module 7 — Document Processing Pipeline

### The Concept: Orchestration

The processing pipeline connects all the services you built. When triggered, it runs these steps in order:

1. Fetch the document from the database
2. Set status to `"processing"`
3. Run OCR to extract text
4. Classify the document type (invoice, bank statement, etc.)
5. Call the LLM to extract structured data fields
6. Save the structured data to the correct table
7. Add the text to ChromaDB for search
8. Set status to `"completed"`

If any step throws an error, the `except` block catches it, records the error message, and sets status to `"failed"`.

### Step 11.1 — Write `backend/app/api/processing.py`

```python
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
```

**Key concepts:**

- `uuid.uuid4()` — Generates a random universally unique ID like `"550e8400-e29b-41d4-a716-446655440000"`. Used as the primary key for all database rows.
- `data.get("invoice_number")` — Safely retrieves a value from a dictionary. Returns `None` if the key doesn't exist, instead of raising a `KeyError`.
- `self.db.add(invoice)` + `self.db.commit()` — `add()` stages the object in memory; `commit()` writes it to the database permanently.
- `document.upload_date.isoformat()` — Converts a Python `datetime` object to a standard ISO 8601 string like `"2026-06-04T10:00:00"`.

---

## 12. Module 8 — API Endpoints

### The Concept: FastAPI Routing

API endpoints are the URLs the frontend calls. FastAPI uses Python **decorators** to register a function as the handler for a specific URL and HTTP method.

FastAPI automatically handles:
- Parsing JSON request bodies into Python objects
- Serializing Python return values to JSON
- Dependency injection (e.g., creating a database session per request)
- Interactive docs at `/docs`

### Step 12.1 — Write `backend/app/api/endpoints.py`

```python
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
```

**Key concepts explained:**

| Code | What it does |
|------|-------------|
| `@router.post("/upload", response_model=...)` | Registers the function as a POST handler. `response_model` validates and shapes the return value. |
| `file: UploadFile = File(...)` | FastAPI parses the multipart file upload and provides an `UploadFile` object. |
| `db: Session = Depends(get_db)` | **Dependency injection.** FastAPI calls `get_db()` automatically and passes the session to your function. |
| `background_tasks.add_task(fn, arg)` | Runs `fn(arg)` in the background after the HTTP response is sent. OCR+LLM can take 10–30 seconds — don't make the user wait. |
| `raise HTTPException(status_code=404, ...)` | Returns an HTTP error response. FastAPI converts it to the correct JSON error format. |
| `shutil.copyfileobj(file.file, buffer)` | Efficiently copies the uploaded file to disk without loading the entire file into RAM. |

---

## 13. Module 9 — FastAPI Main Application

This is the entry point that wires everything together.

### Step 13.1 — Write `backend/app/main.py`

```python
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from .api.endpoints import router
from .core.database import engine, Base
from .core.config import settings
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

app = FastAPI(
    title="Financial Document AI Platform",
    description="AI-powered financial document processing and analysis platform",
    version="1.0.0"
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(router, prefix="/api")


@app.on_event("startup")
async def startup_event():
    """Create database tables on startup"""
    try:
        Base.metadata.create_all(bind=engine)
        logger.info("Database tables created successfully")
    except Exception as e:
        logger.error(f"Failed to create database tables: {e}")


@app.get("/")
async def root():
    return {
        "message": "Financial Document AI Platform",
        "version": "1.0.0",
        "docs": "/docs"
    }


@app.get("/health")
async def health_check():
    return {"status": "healthy"}


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(
        "app.main:app",
        host=settings.API_HOST,
        port=settings.API_PORT,
        reload=True
    )
```

**Explanation:**

- `app.add_middleware(CORSMiddleware, allow_origins=["*"])` — **CORS** (Cross-Origin Resource Sharing) is a browser security policy. By default, a webpage on `localhost:8501` cannot make requests to `localhost:8000` because they are different origins. This middleware disables that restriction.
- `app.include_router(router, prefix="/api")` — Registers all routes from `endpoints.py`. The `prefix="/api"` means a route defined as `@router.post("/upload")` becomes accessible at `/api/upload`.
- `@app.on_event("startup")` — Runs once when the server starts. `Base.metadata.create_all(bind=engine)` looks at all model classes that inherit from `Base` and creates their tables in PostgreSQL if they don't exist yet.

---

## 14. Module 10 — Streamlit Frontend

### The Concept: Streamlit's Execution Model

Unlike traditional web frameworks, Streamlit re-runs your entire Python script **from top to bottom** every time the user interacts (clicks a button, types in a field). This is unusual but makes the code simple to read and write.

`st.session_state` is a dictionary that **persists between reruns**. Use it to store things that should survive an interaction, like chat history.

### Step 14.1 — Write `frontend/requirements.txt`

```txt
streamlit==1.28.1
requests==2.31.0
pandas==2.1.0
```

### Step 14.2 — Write `frontend/app.py`

```python
import streamlit as st
import requests
import pandas as pd
from datetime import datetime

# Configuration
API_BASE_URL = "http://localhost:8000/api"

# Page configuration — must be the first Streamlit call
st.set_page_config(
    page_title="Financial Document AI Platform",
    page_icon="📊",
    layout="wide"
)

# Custom CSS for styled message boxes
st.markdown("""
<style>
    .main-header { font-size: 2.5rem; font-weight: bold; color: #1f77b4; }
    .upload-section { background-color: #f0f2f6; padding: 2rem; border-radius: 10px; }
    .chat-message { padding: 1rem; border-radius: 10px; margin-bottom: 1rem; }
    .user-message { background-color: #e3f2fd; border-left: 4px solid #1f77b4; }
    .assistant-message { background-color: #f1f8e9; border-left: 4px solid #4caf50; }
</style>
""", unsafe_allow_html=True)

# Sidebar navigation
st.sidebar.title("Navigation")
page = st.sidebar.radio("Go to", [
    "Upload Documents",
    "Document List",
    "Query Documents",
    "Financial Summary"
])


def upload_document_page():
    st.markdown('<div class="main-header">📤 Upload Financial Documents</div>', unsafe_allow_html=True)

    uploaded_file = st.file_uploader(
        "Upload a PDF financial document (invoice, bank statement, P&L report, GST filing)",
        type=['pdf'],
        help="Supported formats: PDF only"
    )

    if uploaded_file:
        st.success(f"File selected: {uploaded_file.name}")

        if st.button("Upload & Process", type="primary"):
            with st.spinner("Uploading document..."):
                files = {"file": (uploaded_file.name, uploaded_file, "application/pdf")}
                try:
                    response = requests.post(f"{API_BASE_URL}/upload", files=files)
                    if response.status_code == 200:
                        result = response.json()
                        st.success(f"Document uploaded! ID: {result['document_id']}")

                        st.info("Starting document processing...")
                        process_response = requests.post(
                            f"{API_BASE_URL}/process/{result['document_id']}"
                        )
                        if process_response.status_code == 200:
                            st.success("Processing started! Check the Document List page for status.")
                        else:
                            st.warning("Upload successful, but processing failed to start.")
                    else:
                        st.error(f"Upload failed: {response.text}")
                except Exception as e:
                    st.error(f"Error uploading document: {str(e)}")


def document_list_page():
    st.markdown('<div class="main-header">📋 Document List</div>', unsafe_allow_html=True)

    try:
        response = requests.get(f"{API_BASE_URL}/documents")
        if response.status_code == 200:
            documents = response.json()

            if not documents:
                st.info("No documents uploaded yet.")
                return

            df_data = []
            for doc in documents:
                df_data.append({
                    "ID": doc['id'][:8] + "...",
                    "File Name": doc['file_name'],
                    "Type": doc['document_type'],
                    "Status": doc['status'],
                    "Upload Date": datetime.fromisoformat(doc['upload_date']).strftime("%Y-%m-%d %H:%M")
                })

            df = pd.DataFrame(df_data)
            st.dataframe(df, use_container_width=True)

            st.subheader("Document Details")
            selected_doc = st.selectbox(
                "Select a document to view details",
                options=documents,
                format_func=lambda x: f"{x['file_name']} ({x['status']})"
            )

            if selected_doc:
                col1, col2 = st.columns(2)
                with col1:
                    st.metric("Status", selected_doc['status'])
                    st.metric("Document Type", selected_doc['document_type'])
                with col2:
                    st.metric("Upload Date", datetime.fromisoformat(
                        selected_doc['upload_date']).strftime("%Y-%m-%d"))
                    if selected_doc['processed_date']:
                        st.metric("Processed Date", datetime.fromisoformat(
                            selected_doc['processed_date']).strftime("%Y-%m-%d"))

                if st.button("View Extracted Data"):
                    detail_response = requests.get(f"{API_BASE_URL}/documents/{selected_doc['id']}")
                    if detail_response.status_code == 200:
                        detail = detail_response.json()
                        st.json(detail['extracted_data'])
        else:
            st.error(f"Failed to fetch documents: {response.text}")
    except Exception as e:
        st.error(f"Error fetching documents: {str(e)}")


def query_documents_page():
    st.markdown('<div class="main-header">🔍 Query Documents</div>', unsafe_allow_html=True)
    st.subheader("Ask questions about your financial documents")

    if "chat_history" not in st.session_state:
        st.session_state.chat_history = []

    for message in st.session_state.chat_history:
        if message["role"] == "user":
            st.markdown(
                f'<div class="chat-message user-message"><strong>You:</strong> {message["content"]}</div>',
                unsafe_allow_html=True
            )
        else:
            st.markdown(
                f'<div class="chat-message assistant-message"><strong>AI:</strong> {message["content"]}</div>',
                unsafe_allow_html=True
            )

    query = st.text_input("Enter your question:", key="query_input")

    col1, col2 = st.columns([1, 5])
    with col1:
        n_results = st.number_input("Top K results", min_value=1, max_value=10, value=5)

    if st.button("Ask", type="primary") and query:
        st.session_state.chat_history.append({"role": "user", "content": query})

        with st.spinner("Searching documents..."):
            try:
                response = requests.post(
                    f"{API_BASE_URL}/query",
                    json={"query": query, "n_results": n_results}
                )

                if response.status_code == 200:
                    result = response.json()
                    st.session_state.chat_history.append({
                        "role": "assistant",
                        "content": result['answer']
                    })

                    if result['sources']:
                        st.subheader("Sources")
                        for i, source in enumerate(result['sources'], 1):
                            with st.expander(f"Source {i} (Relevance: {source['relevance']:.2f})"):
                                st.text(source['text'])
                                st.json(source['metadata'])

                    st.rerun()
                else:
                    st.error(f"Query failed: {response.text}")
            except Exception as e:
                st.error(f"Error querying documents: {str(e)}")

    if st.button("Clear Chat"):
        st.session_state.chat_history = []
        st.rerun()


def financial_summary_page():
    st.markdown('<div class="main-header">📊 Financial Summary</div>', unsafe_allow_html=True)

    try:
        response = requests.get(f"{API_BASE_URL}/summary")
        if response.status_code == 200:
            summary = response.json()

            col1, col2, col3, col4 = st.columns(4)
            with col1:
                st.metric("Total Documents", summary['total_documents'])
            with col2:
                st.metric("Total Invoices", summary['total_invoices'])
            with col3:
                st.metric("Total Invoice Amount", f"${summary['total_invoice_amount']:,.2f}")
            with col4:
                st.metric("Total Transactions", summary['total_transactions'])

            st.subheader("Documents by Type")
            doc_types = summary['documents_by_type']
            if doc_types:
                df_types = pd.DataFrame(list(doc_types.items()), columns=['Type', 'Count'])
                st.bar_chart(df_types.set_index('Type'))
            else:
                st.info("No documents to display.")
        else:
            st.error(f"Failed to fetch summary: {response.text}")
    except Exception as e:
        st.error(f"Error fetching summary: {str(e)}")


# Page routing
if page == "Upload Documents":
    upload_document_page()
elif page == "Document List":
    document_list_page()
elif page == "Query Documents":
    query_documents_page()
elif page == "Financial Summary":
    financial_summary_page()
```

**Key Streamlit concepts explained:**

| Code | What it does |
|------|-------------|
| `st.set_page_config(...)` | Must be the very first Streamlit call. Sets title, icon, layout. |
| `st.sidebar.radio(...)` | Creates a radio button group in the sidebar. Returns the selected value. |
| `st.file_uploader(...)` | Shows a file upload widget. Returns the uploaded file object, or `None` if nothing is uploaded. |
| `st.spinner("...")` | Shows a loading spinner while the code inside the `with` block runs. |
| `st.session_state` | A persistent dictionary — survives reruns. Used here to store the chat history. |
| `st.rerun()` | Manually forces a full rerun of the script. Used after adding a chat message so it displays immediately. |
| `st.columns(4)` | Creates 4 equal-width columns side by side. Returns a list of column objects. |
| `st.metric(label, value)` | Shows a large metric card with a label and value — perfect for dashboards. |

---

## 15. Module 11 — Database Schema (SQL)

Even though SQLAlchemy can create tables from models, we also write a raw SQL initialization script. Docker uses this to set up the database when the PostgreSQL container first starts.

### Step 15.1 — Write `database/init.sql`

```sql
-- Initialize database schema
-- This runs automatically when the PostgreSQL Docker container starts for the first time

CREATE TABLE IF NOT EXISTS documents (
    id VARCHAR PRIMARY KEY,
    file_name VARCHAR NOT NULL,
    file_path VARCHAR NOT NULL,
    document_type VARCHAR DEFAULT 'unknown',
    status VARCHAR DEFAULT 'pending',
    upload_date TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    processed_date TIMESTAMP WITH TIME ZONE,
    error_message TEXT,
    raw_text TEXT
);

CREATE TABLE IF NOT EXISTS invoices (
    id VARCHAR PRIMARY KEY,
    document_id VARCHAR NOT NULL REFERENCES documents(id),
    invoice_number VARCHAR,
    vendor_name VARCHAR,
    invoice_date TIMESTAMP WITH TIME ZONE,
    due_date TIMESTAMP WITH TIME ZONE,
    gst_number VARCHAR,
    total_amount FLOAT,
    subtotal FLOAT,
    tax_amount FLOAT,
    line_items JSONB,
    confidence_score FLOAT,
    extracted_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

CREATE TABLE IF NOT EXISTS transactions (
    id VARCHAR PRIMARY KEY,
    document_id VARCHAR NOT NULL REFERENCES documents(id),
    account_number VARCHAR,
    transaction_date TIMESTAMP WITH TIME ZONE,
    description VARCHAR,
    debit_amount FLOAT,
    credit_amount FLOAT,
    balance FLOAT,
    extracted_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

CREATE TABLE IF NOT EXISTS pnl (
    id VARCHAR PRIMARY KEY,
    document_id VARCHAR NOT NULL REFERENCES documents(id),
    period_start TIMESTAMP WITH TIME ZONE,
    period_end TIMESTAMP WITH TIME ZONE,
    revenue FLOAT,
    cost_of_goods_sold FLOAT,
    gross_profit FLOAT,
    operating_expenses FLOAT,
    net_profit FLOAT,
    confidence_score FLOAT,
    extracted_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

-- Create indexes for efficient querying
CREATE INDEX IF NOT EXISTS idx_documents_status ON documents(status);
CREATE INDEX IF NOT EXISTS idx_documents_type ON documents(document_type);
CREATE INDEX IF NOT EXISTS idx_documents_upload_date ON documents(upload_date);
CREATE INDEX IF NOT EXISTS idx_invoices_document_id ON invoices(document_id);
CREATE INDEX IF NOT EXISTS idx_invoices_vendor ON invoices(vendor_name);
CREATE INDEX IF NOT EXISTS idx_invoices_date ON invoices(invoice_date);
CREATE INDEX IF NOT EXISTS idx_transactions_document_id ON transactions(document_id);
CREATE INDEX IF NOT EXISTS idx_transactions_date ON transactions(transaction_date);
CREATE INDEX IF NOT EXISTS idx_pnl_document_id ON pnl(document_id);
```

**SQL concepts explained:**

- `CREATE TABLE IF NOT EXISTS` — Creates the table only if it doesn't already exist. Safe to run multiple times.
- `VARCHAR PRIMARY KEY` — A text column that uniquely identifies every row. We use UUID strings.
- `REFERENCES documents(id)` — A foreign key constraint. The database enforces that you cannot insert a row with a `document_id` that doesn't exist in the `documents` table.
- `JSONB` — PostgreSQL's binary JSON type. Efficient for storing and querying JSON data like line items.
- `CREATE INDEX` — Speeds up queries that filter by that column. Without indexes, PostgreSQL has to scan every row.

---

## 16. Module 12 — Docker Setup

Docker packages your app into containers that run identically on any machine. You need three containers: database, backend, and frontend.

### Step 16.1 — Write `backend/Dockerfile`

```dockerfile
FROM python:3.11-slim

# Install system dependencies for OCR
RUN apt-get update && apt-get install -y \
    tesseract-ocr \
    libgl1-mesa-glx \
    libglib2.0-0 \
    && rm -rf /var/lib/apt/lists/*

WORKDIR /app

# Copy and install Python dependencies
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copy application code
COPY backend/ ./backend/
COPY .env* ./

EXPOSE 8000

CMD ["uvicorn", "backend.app.main:app", "--host", "0.0.0.0", "--port", "8000"]
```

**Dockerfile explained line by line:**

- `FROM python:3.11-slim` — Starts from an official Python image. `slim` means minimal OS, smaller image size.
- `RUN apt-get install -y tesseract-ocr` — Installs Tesseract inside the container. This is the system-level OCR engine that `pytesseract` Python library calls.
- `WORKDIR /app` — Sets the working directory inside the container. All subsequent commands run from here.
- `COPY requirements.txt .` then `RUN pip install` — Install dependencies before copying the full app code. This is intentional: Docker caches each layer. If your code changes but `requirements.txt` doesn't, Docker reuses the cached dependency layer — much faster builds.
- `EXPOSE 8000` — Documents that the container listens on port 8000. Does not actually open the port; that is done in `docker-compose.yml`.
- `CMD [...]` — The command that runs when the container starts.

### Step 16.2 — Write `frontend/Dockerfile`

```dockerfile
FROM python:3.11-slim

WORKDIR /app

COPY frontend/requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY frontend/app.py .

EXPOSE 8501

CMD ["streamlit", "run", "app.py", "--server.port=8501", "--server.address=0.0.0.0"]
```

### Step 16.3 — Write `docker-compose.yml`

```yaml
version: '3.8'

services:
  postgres:
    image: postgres:15-alpine
    container_name: financial-docs-db
    environment:
      POSTGRES_USER: postgres
      POSTGRES_PASSWORD: password
      POSTGRES_DB: financial_docs
    ports:
      - "5432:5432"
    volumes:
      - postgres_data:/var/lib/postgresql/data
      - ./database/init.sql:/docker-entrypoint-initdb.d/init.sql
    healthcheck:
      test: ["CMD-SHELL", "pg_isready -U postgres"]
      interval: 10s
      timeout: 5s
      retries: 5

  backend:
    build:
      context: .
      dockerfile: backend/Dockerfile
    container_name: financial-docs-api
    environment:
      DATABASE_URL: postgresql://postgres:password@postgres:5432/financial_docs
      OPENAI_API_KEY: ${OPENAI_API_KEY}
      ANTHROPIC_API_KEY: ${ANTHROPIC_API_KEY}
      CHROMA_PERSIST_DIRECTORY: ./chroma_db
      EMBEDDING_MODEL: sentence-transformers/all-MiniLM-L6-v2
      API_HOST: 0.0.0.0
      API_PORT: 8000
      UPLOAD_DIR: ./uploads
    ports:
      - "8000:8000"
    volumes:
      - backend_uploads:/app/uploads
      - chroma_db:/app/chroma_db
    depends_on:
      postgres:
        condition: service_healthy
    restart: unless-stopped

  frontend:
    build:
      context: .
      dockerfile: frontend/Dockerfile
    container_name: financial-docs-ui
    ports:
      - "8501:8501"
    depends_on:
      - backend
    restart: unless-stopped

volumes:
  postgres_data:
  backend_uploads:
  chroma_db:
```

**Docker Compose concepts explained:**

| Key | Meaning |
|-----|---------|
| `image: postgres:15-alpine` | Use this pre-built image from Docker Hub, don't build it |
| `build: context: .` | Build this image from the Dockerfile in the current directory |
| `ports: "8000:8000"` | Map host port 8000 to container port 8000. Format: `"host:container"` |
| `volumes: postgres_data:/var/lib/postgresql/data` | Named volume: data persists even when the container stops |
| `./database/init.sql:/docker-entrypoint-initdb.d/init.sql` | Mounts your SQL file into a special folder PostgreSQL runs on first boot |
| `depends_on: postgres: condition: service_healthy` | Backend only starts after PostgreSQL passes its health check |
| `${OPENAI_API_KEY}` | Docker reads this from your `.env` file and injects it as an environment variable |
| `restart: unless-stopped` | Container automatically restarts after a crash |

> **Important:** The backend connects to the database using `@postgres:5432` (not `@localhost`). Inside Docker Compose, containers reach each other by their **service name** (`postgres`), not localhost.

---

## 17. Running the Full Application

You have written all the code. Now let's run it.

### Option A — Run with Docker (Recommended)

This is the simplest approach. Docker handles everything.

```bash
# From the project root directory (financial-doc-ai-platform/)
# Make sure Docker Desktop is running first

# Build images and start all containers
docker compose up --build
```

The first run takes 5–15 minutes as Docker downloads images and installs packages. Subsequent runs are fast.

You will see logs from all three services. Wait until you see:
```
financial-docs-api  | INFO:     Application startup complete.
financial-docs-ui   | You can now view your Streamlit app in your browser.
```

**Access the app:**
- Frontend: http://localhost:8501
- API Docs: http://localhost:8000/docs
- Health check: http://localhost:8000/health

**Run in background (detached mode):**
```bash
docker compose up -d --build
```

**Stop everything:**
```bash
docker compose down
```

**Stop and delete all stored data (fresh start):**
```bash
docker compose down -v
```

**View logs:**
```bash
docker compose logs -f backend    # Follow backend logs
docker compose logs -f frontend   # Follow frontend logs
docker compose logs postgres      # View database logs
```

---

### Option B — Run Locally Without Docker

Use this approach when you want faster code iteration (no need to rebuild Docker images on every change).

**Terminal 1 — Start the database only via Docker:**
```bash
docker compose up -d postgres
```

**Terminal 2 — Run the backend:**
```bash
# Activate virtual environment
source .venv/bin/activate

# Export environment variables
export DATABASE_URL=postgresql://postgres:password@localhost:5432/financial_docs
export OPENAI_API_KEY=sk-your-key-here
export ANTHROPIC_API_KEY=sk-ant-your-key-here

# Run the FastAPI server with auto-reload
uvicorn backend.app.main:app --reload --host 0.0.0.0 --port 8000
```

**Terminal 3 — Run the frontend:**
```bash
source .venv/bin/activate
streamlit run frontend/app.py
```

> With `--reload`, the backend automatically restarts whenever you save a Python file. Very useful during development.

---

## 18. Testing Your Application

### Step 18.1 — Test the Health Endpoint

Open a browser or run in terminal:
```bash
curl http://localhost:8000/health
# Expected: {"status":"healthy"}
```

### Step 18.2 — Explore the Interactive API Docs

Open http://localhost:8000/docs in your browser. You will see a **Swagger UI** — a web page that documents every endpoint and lets you try them with real requests.

Try this sequence:

1. **Click `POST /api/upload`** → Click "Try it out" → Upload a PDF file → Click "Execute"
2. **Copy the `document_id`** from the response
3. **Click `POST /api/process/{doc_id}`** → Paste your `document_id` → Click "Execute"
4. **Click `GET /api/status/{doc_id}`** → Check the status (it will change from `pending` → `processing` → `completed`)
5. **Click `GET /api/documents/{doc_id}`** → View the extracted structured data
6. **Click `POST /api/query`** → Try: `{"query": "What is the total amount?", "n_results": 5}`

### Step 18.3 — Test the Frontend End-to-End

1. Open http://localhost:8501
2. Go to **Upload Documents**
3. Upload a PDF invoice
4. Click **Upload & Process**
5. Go to **Document List** — refresh and watch the status change to "completed"
6. Click **View Extracted Data** — you should see vendor name, amounts, etc.
7. Go to **Query Documents**
8. Type: *"What is the vendor name?"* and click **Ask**
9. Go to **Financial Summary** — verify totals are updating

### Step 18.4 — Inspect the Database Directly

```bash
# Connect to the running PostgreSQL container
docker exec -it financial-docs-db psql -U postgres -d financial_docs

# Inside the psql shell, try these commands:
\dt                           -- List all tables
SELECT * FROM documents;      -- View all documents
SELECT * FROM invoices;       -- View extracted invoice data
SELECT id, vendor_name, total_amount FROM invoices;  -- View specific columns
\q                            -- Exit
```

### Step 18.5 — Check for Processing Errors

If a document is stuck in "processing" or shows "failed":
```bash
# Check the backend logs
docker compose logs backend

# Or if running locally, check your terminal output
# Look for lines starting with ERROR or WARNING
```

---

## 19. Troubleshooting Common Errors

### Error: `ModuleNotFoundError: No module named 'xyz'`

**Cause:** A package is not installed, or the virtual environment is not activated.

**Fix:**
```bash
source .venv/bin/activate      # Activate virtual environment
pip install -r requirements.txt  # Reinstall dependencies
```

---

### Error: `OPENAI_API_KEY is not set` or `AuthenticationError`

**Cause:** Your `.env` file has a missing or incorrect API key.

**Fix:**
1. Open `.env` and verify the key starts with `sk-`
2. Ensure there are no spaces around the `=` sign
3. Ensure the key is not wrapped in quotes (it should be plain text)
4. Restart the backend after changing `.env`

---

### Error: `Connection refused` on port 5432

**Cause:** PostgreSQL is not running.

**Fix:**
```bash
docker compose ps           # Check if postgres container is running
docker compose up -d postgres  # Start it if not running
docker compose logs postgres   # Check for startup errors
```

---

### Error: `CORS error` in browser console

**Cause:** Frontend is calling a different port than where the backend is running.

**Fix:**
1. Confirm the backend is running on port 8000: http://localhost:8000/health
2. Check that `API_BASE_URL = "http://localhost:8000/api"` in `frontend/app.py`
3. If using Docker, the frontend container calls the backend via Docker network, not `localhost` — update `API_BASE_URL` to `"http://backend:8000/api"` when running inside Docker

---

### Error: `Document stuck in 'processing'`

**Cause:** The background processing task crashed silently.

**Fix:**
```bash
docker compose logs -f backend  # Watch backend logs in real time
```

Common sub-causes:
- PDF is password-protected → Remove the password protection first
- PDF is corrupted → Try opening it in Adobe Reader
- OpenAI API call failed → Check your API credits at platform.openai.com

---

### Error: `Docker: port is already allocated`

**Cause:** Another process is using port 5432, 8000, or 8501.

**Fix:**
```bash
# Find what is using port 8000 (Mac/Linux)
lsof -i :8000

# Kill that process (replace PID with the actual process ID)
kill -9 <PID>

# Or change the port in docker-compose.yml
# Example: change "8000:8000" to "8001:8000" to use port 8001 on your machine
```

---

### Error: `ChromaDB: collection not found` or vectors not returning

**Cause:** The vector store data was deleted, or documents were not indexed.

**Fix:**
```bash
# Complete fresh start (deletes all data including ChromaDB vectors)
docker compose down -v
docker compose up --build
```

Then re-upload and reprocess your documents.

---

## 20. What You Learned & What to Study Next

### What You Built

You built a complete full-stack AI-powered web application from scratch:

| Layer | Technology | What you did |
|-------|-----------|--------------|
| Frontend | Streamlit | Built 4-page UI with file upload, data display, chat interface, dashboard |
| Backend | FastAPI | Created 7 REST API endpoints with validation, error handling, background tasks |
| Database | PostgreSQL + SQLAlchemy | Defined 4 ORM models, wrote SQL schema, performed CRUD operations |
| OCR | pdfplumber + PyMuPDF + Tesseract | Built multi-engine fallback text extraction pipeline |
| AI Extraction | OpenAI GPT-4 | Wrote prompts for structured data extraction from 3 document types |
| Search | ChromaDB + Sentence Transformers | Built a RAG pipeline with chunking, embedding, vector search, and answer generation |
| Infrastructure | Docker + Docker Compose | Containerized 3 services with health checks, volumes, and dependencies |

### Key Engineering Concepts You Practiced

- **Separation of concerns** — Each service has one job (OCR, LLM, RAG)
- **Dependency injection** — FastAPI's `Depends()` for database sessions
- **Background tasks** — Non-blocking processing with `BackgroundTasks`
- **Error handling** — `try/except` at every integration boundary
- **Configuration management** — Environment variables instead of hard-coded values
- **Type hints** — Documenting function signatures for maintainability
- **ORM patterns** — Mapping Python classes to database tables

### What to Study Next

#### Deepen Your Python
- **Real Python** — https://realpython.com (free tutorials)
- **Python Official Docs** — https://docs.python.org/3/tutorial/

#### Deepen Your Backend Skills
- **FastAPI Official Tutorial** — https://fastapi.tiangolo.com/tutorial/
- **SQLAlchemy Tutorial** — https://docs.sqlalchemy.org/en/20/tutorial/
- **PostgreSQL Tutorial** — https://www.postgresqltutorial.com/

#### Learn About AI/ML
- **OpenAI API Docs** — https://platform.openai.com/docs
- **LangChain** — https://python.langchain.com (framework that simplifies LLM workflows)
- **Hugging Face** — https://huggingface.co (thousands of open-source models)

#### Learn About Infrastructure
- **Docker Official Tutorial** — https://docs.docker.com/get-started/
- **SQL and Databases** — https://sqlbolt.com (interactive SQL lessons)

### Project Extension Ideas

Once you are comfortable with the codebase, try extending it:

1. **Add GST filing support** — Add extraction prompts and a new model for GST returns
2. **Add user authentication** — Use FastAPI's security utilities to add login/logout
3. **Add email notifications** — Send an email when a document finishes processing
4. **Improve classification** — Replace keyword matching with an LLM-based classifier for better accuracy
5. **Add export** — Add a CSV download button to the Document List page
6. **Add a progress bar** — Poll the `/status` endpoint every 3 seconds and show real-time progress
7. **Write unit tests** — Use `pytest` to test each service method in isolation

---

## Appendix: Quick Reference

### Commands Cheat Sheet

```bash
# Start everything
docker compose up --build

# Start in background
docker compose up -d --build

# Stop everything
docker compose down

# View logs
docker compose logs -f backend

# Enter a running container's shell
docker exec -it financial-docs-api bash

# Connect to database
docker exec -it financial-docs-db psql -U postgres -d financial_docs

# Activate virtual environment
source .venv/bin/activate        # Mac/Linux
.venv\Scripts\activate           # Windows

# Install dependencies
pip install -r requirements.txt

# Run backend locally
uvicorn backend.app.main:app --reload --host 0.0.0.0 --port 8000

# Run frontend locally
streamlit run frontend/app.py

# Run tests
pytest
```

### File Map: Where Is Each Feature?

| Feature | File |
|---------|------|
| App settings & API keys | `backend/app/core/config.py` |
| Database connection | `backend/app/core/database.py` |
| Document/Invoice/Transaction/P&L models | `backend/app/models/` |
| PDF text extraction | `backend/app/services/ocr_service.py` |
| GPT-4 data extraction | `backend/app/services/llm_service.py` |
| Vector search & Q&A | `backend/app/services/rag_service.py` |
| Request/Response shapes | `backend/app/api/schemas.py` |
| Processing orchestration | `backend/app/api/processing.py` |
| API endpoints (routes) | `backend/app/api/endpoints.py` |
| App startup & CORS | `backend/app/main.py` |
| Frontend UI | `frontend/app.py` |
| Database tables (SQL) | `database/init.sql` |
| Docker orchestration | `docker-compose.yml` |
| Environment variables | `.env` (never commit this) |

### Default Ports

| Service | Port | URL |
|---------|------|-----|
| Frontend (Streamlit) | 8501 | http://localhost:8501 |
| Backend (FastAPI) | 8000 | http://localhost:8000 |
| API Docs (Swagger) | 8000 | http://localhost:8000/docs |
| Database (PostgreSQL) | 5432 | `localhost:5432` (use psql) |

### API Endpoints Summary

| Method | Endpoint | Purpose |
|--------|----------|---------|
| `POST` | `/api/upload` | Upload a PDF document |
| `POST` | `/api/process/{doc_id}` | Start OCR + AI processing |
| `GET` | `/api/status/{doc_id}` | Check processing status |
| `GET` | `/api/documents` | List all documents |
| `GET` | `/api/documents/{doc_id}` | Get extracted data for one document |
| `POST` | `/api/query` | Ask a natural language question |
| `GET` | `/api/summary` | Get aggregate financial metrics |
| `GET` | `/health` | Check if backend is running |

---

**Document Version:** 2.0  
**Last Updated:** June 2026  
**Written For:** New developers building the Financial Document AI Platform from scratch
