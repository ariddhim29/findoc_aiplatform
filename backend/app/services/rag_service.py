from chromadb import PersistentClient
from chromadb.utils import embedding_functions
from typing import List, Dict, Any
from ..core.config import settings
import logging

logger = logging.getLogger(__name__)


class RAGService:
    """RAG pipeline for document querying with vector store"""

    def __init__(self):
        self.client = PersistentClient(path=settings.CHROMA_PERSIST_DIRECTORY)
        # Use ChromaDB's default embedding function (no external dependencies)
        self.embedding_function = embedding_functions.DefaultEmbeddingFunction()
        self.collection = self.client.get_or_create_collection(
            name="financial_documents",
            embedding_function=self.embedding_function,
            metadata={"hnsw:space": "cosine"}
        )

    def add_document(self, doc_id: str, text: str, metadata: Dict[str, Any]):
        """Add document text to vector store"""
        try:
            chunks = self._chunk_text(text, chunk_size=500, overlap=50)
            ids = [f"{doc_id}_{i}" for i in range(len(chunks))]
            metadatas = [{**metadata, "chunk_index": i} for i in range(len(chunks))]
            self.collection.add(
                ids=ids,
                documents=chunks,
                metadatas=metadatas
            )
            logger.info(f"Added {len(chunks)} chunks for document {doc_id} to vector store")
        except Exception as e:
            logger.error(f"Failed to add document to vector store: {e}")

    def query(self, query_text: str, n_results: int = 5) -> List[Dict[str, Any]]:
        """Query vector store for relevant document chunks"""
        try:
            results = self.collection.query(
                query_texts=[query_text],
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
                model="gpt-3.5-turbo",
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