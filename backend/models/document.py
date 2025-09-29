import os
import logging
from typing import List, Dict, Any, Optional
import asyncio
from datetime import datetime
import hashlib
import json

# Document processing libraries
import PyPDF2
from docx import Document
import pandas as pd
import openpyxl

# ML libraries
from sentence_transformers import SentenceTransformer
import numpy as np
import faiss
import pickle

logger = logging.getLogger(__name__)

class DocumentProcessor:
    def __init__(self):
        self.embedding_model = None
        self.documents_db = "documents_db.json"
        self.embeddings_index = None
        self.chunk_size = 500
        self.chunk_overlap = 50
        
    async def initialize(self):
        """Initialize the document processor"""
        try:
            # Load sentence transformer model
            self.embedding_model = SentenceTransformer('all-MiniLM-L6-v2')
            logger.info("Document processor initialized successfully")
            
            # Load existing documents database
            await self._load_documents_db()
            
        except Exception as e:
            logger.error(f"Document processor initialization failed: {str(e)}")
            raise Exception(f"Failed to initialize document processor: {str(e)}")
    
    async def _load_documents_db(self):
        """Load documents database from file"""
        try:
            if os.path.exists(self.documents_db):
                with open(self.documents_db, 'r', encoding='utf-8') as f:
                    self.documents_data = json.load(f)
            else:
                self.documents_data = {"documents": [], "embeddings": []}
                
            # Load embeddings index if available
            if os.path.exists("embeddings_index.pkl"):
                with open("embeddings_index.pkl", "rb") as f:
                    self.embeddings_index = pickle.load(f)
            else:
                # Create new index
                self.embeddings_index = faiss.IndexFlatIP(384)  # 384 is the dimension of all-MiniLM-L6-v2
                
        except Exception as e:
            logger.error(f"Failed to load documents database: {str(e)}")
            self.documents_data = {"documents": [], "embeddings": []}
            self.embeddings_index = faiss.IndexFlatIP(384)
    
    async def _save_documents_db(self):
        """Save documents database to file"""
        try:
            with open(self.documents_db, 'w', encoding='utf-8') as f:
                json.dump(self.documents_data, f, indent=2, ensure_ascii=False)
            
            # Save embeddings index
            with open("embeddings_index.pkl", "wb") as f:
                pickle.dump(self.embeddings_index, f)
                
        except Exception as e:
            logger.error(f"Failed to save documents database: {str(e)}")
    
    def _extract_text_from_pdf(self, file_path: str) -> str:
        """Extract text from PDF file"""
        try:
            text = ""
            with open(file_path, 'rb') as file:
                pdf_reader = PyPDF2.PdfReader(file)
                for page in pdf_reader.pages:
                    text += page.extract_text() + "\n"
            return text
        except Exception as e:
            logger.error(f"Failed to extract text from PDF: {str(e)}")
            return ""
    
    def _extract_text_from_docx(self, file_path: str) -> str:
        """Extract text from DOCX file"""
        try:
            doc = Document(file_path)
            text = ""
            for paragraph in doc.paragraphs:
                text += paragraph.text + "\n"
            return text
        except Exception as e:
            logger.error(f"Failed to extract text from DOCX: {str(e)}")
            return ""
    
    def _extract_text_from_csv(self, file_path: str) -> str:
        """Extract text from CSV file"""
        try:
            df = pd.read_csv(file_path)
            # Convert DataFrame to text representation
            text = f"CSV Data with {len(df)} rows and {len(df.columns)} columns:\n\n"
            text += f"Columns: {', '.join(df.columns.tolist())}\n\n"
            text += df.head(10).to_string()
            return text
        except Exception as e:
            logger.error(f"Failed to extract text from CSV: {str(e)}")
            return ""
    
    def _extract_text_from_txt(self, file_path: str) -> str:
        """Extract text from TXT file"""
        try:
            with open(file_path, 'r', encoding='utf-8') as file:
                return file.read()
        except Exception as e:
            logger.error(f"Failed to extract text from TXT: {str(e)}")
            return ""
    
    def _extract_text(self, file_path: str) -> str:
        """Extract text from various file formats"""
        file_extension = os.path.splitext(file_path)[1].lower()
        
        if file_extension == '.pdf':
            return self._extract_text_from_pdf(file_path)
        elif file_extension == '.docx':
            return self._extract_text_from_docx(file_path)
        elif file_extension == '.csv':
            return self._extract_text_from_csv(file_path)
        elif file_extension == '.txt':
            return self._extract_text_from_txt(file_path)
        else:
            logger.warning(f"Unsupported file format: {file_extension}")
            return ""
    
    def _chunk_text(self, text: str) -> List[str]:
        """Split text into overlapping chunks"""
        if not text.strip():
            return []
        
        words = text.split()
        chunks = []
        
        for i in range(0, len(words), self.chunk_size - self.chunk_overlap):
            chunk = ' '.join(words[i:i + self.chunk_size])
            if chunk.strip():
                chunks.append(chunk)
        
        return chunks
    
    async def process_document(self, file_path: str, filename: str) -> Dict[str, Any]:
        """Process a single document"""
        try:
            # Calculate file hash for deduplication
            with open(file_path, 'rb') as f:
                file_hash = hashlib.md5(f.read()).hexdigest()
            
            # Check if document already processed
            for doc in self.documents_data["documents"]:
                if doc.get("file_hash") == file_hash:
                    logger.info(f"Document {filename} already processed")
                    return {
                        "filename": filename,
                        "file_type": os.path.splitext(filename)[1],
                        "size": os.path.getsize(file_path),
                        "processed_at": datetime.now().isoformat(),
                        "chunks_count": doc["chunks_count"],
                        "status": "already_processed"
                    }
            
            # Extract text
            text = self._extract_text(file_path)
            if not text.strip():
                raise Exception("No text content extracted from document")
            
            # Chunk text
            chunks = self._chunk_text(text)
            
            # Generate embeddings
            embeddings = self.embedding_model.encode(chunks)
            
            # Add to FAISS index
            embeddings_normalized = embeddings / np.linalg.norm(embeddings, axis=1, keepdims=True)
            self.embeddings_index.add(embeddings_normalized.astype('float32'))
            
            # Store document metadata
            doc_info = {
                "filename": filename,
                "file_type": os.path.splitext(filename)[1],
                "size": os.path.getsize(file_path),
                "file_hash": file_hash,
                "processed_at": datetime.now().isoformat(),
                "chunks_count": len(chunks),
                "chunks": chunks,
                "status": "processed"
            }
            
            self.documents_data["documents"].append(doc_info)
            
            # Store embeddings metadata
            start_idx = len(self.documents_data["embeddings"])
            for i, chunk in enumerate(chunks):
                embedding_info = {
                    "document_filename": filename,
                    "chunk_index": i,
                    "chunk_text": chunk,
                    "embedding_index": start_idx + i
                }
                self.documents_data["embeddings"].append(embedding_info)
            
            # Save to database
            await self._save_documents_db()
            
            logger.info(f"Successfully processed document: {filename} ({len(chunks)} chunks)")
            
            return {
                "filename": filename,
                "file_type": os.path.splitext(filename)[1],
                "size": os.path.getsize(file_path),
                "processed_at": datetime.now().isoformat(),
                "chunks_count": len(chunks),
                "status": "processed"
            }
            
        except Exception as e:
            logger.error(f"Document processing failed for {filename}: {str(e)}")
            return {
                "filename": filename,
                "file_type": os.path.splitext(filename)[1],
                "size": os.path.getsize(file_path) if os.path.exists(file_path) else 0,
                "processed_at": datetime.now().isoformat(),
                "chunks_count": 0,
                "status": f"failed: {str(e)}"
            }
    
    async def search_documents(self, query: str, top_k: int = 5) -> List[Dict[str, Any]]:
        """Search documents using semantic similarity"""
        try:
            if not self.embedding_model or self.embeddings_index.ntotal == 0:
                return []
            
            # Generate query embedding
            query_embedding = self.embedding_model.encode([query])
            query_embedding_normalized = query_embedding / np.linalg.norm(query_embedding, axis=1, keepdims=True)
            
            # Search in FAISS index
            scores, indices = self.embeddings_index.search(
                query_embedding_normalized.astype('float32'), 
                min(top_k, self.embeddings_index.ntotal)
            )
            
            # Retrieve results
            results = []
            for score, idx in zip(scores[0], indices[0]):
                if idx >= 0 and idx < len(self.documents_data["embeddings"]):
                    embedding_info = self.documents_data["embeddings"][idx]
                    results.append({
                        "document": embedding_info["document_filename"],
                        "chunk_text": embedding_info["chunk_text"],
                        "similarity_score": float(score),
                        "chunk_index": embedding_info["chunk_index"]
                    })
            
            return results
            
        except Exception as e:
            logger.error(f"Document search failed: {str(e)}")
            return []
    
    async def get_documents(self) -> List[Dict[str, Any]]:
        """Get list of all processed documents"""
        try:
            documents = []
            for doc in self.documents_data["documents"]:
                documents.append({
                    "filename": doc["filename"],
                    "file_type": doc["file_type"],
                    "size": doc["size"],
                    "processed_at": doc["processed_at"],
                    "chunks_count": doc["chunks_count"],
                    "status": doc["status"]
                })
            return documents
            
        except Exception as e:
            logger.error(f"Failed to get documents: {str(e)}")
            return []
    
    async def delete_document(self, filename: str) -> bool:
        """Delete a document and its embeddings"""
        try:
            # Find and remove document
            doc_to_remove = None
            for i, doc in enumerate(self.documents_data["documents"]):
                if doc["filename"] == filename:
                    doc_to_remove = doc
                    del self.documents_data["documents"][i]
                    break
            
            if not doc_to_remove:
                return False
            
            # Remove embeddings
            embeddings_to_remove = []
            for i, emb in enumerate(self.documents_data["embeddings"]):
                if emb["document_filename"] == filename:
                    embeddings_to_remove.append(i)
            
            # Remove in reverse order to maintain indices
            for i in reversed(embeddings_to_remove):
                del self.documents_data["embeddings"][i]
            
            # Rebuild FAISS index
            if len(self.documents_data["embeddings"]) > 0:
                all_chunks = [emb["chunk_text"] for emb in self.documents_data["embeddings"]]
                embeddings = self.embedding_model.encode(all_chunks)
                embeddings_normalized = embeddings / np.linalg.norm(embeddings, axis=1, keepdims=True)
                
                self.embeddings_index = faiss.IndexFlatIP(384)
                self.embeddings_index.add(embeddings_normalized.astype('float32'))
            
            # Save changes
            await self._save_documents_db()
            
            logger.info(f"Successfully deleted document: {filename}")
            return True
            
        except Exception as e:
            logger.error(f"Failed to delete document {filename}: {str(e)}")
            return False
