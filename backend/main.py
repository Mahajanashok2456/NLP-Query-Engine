from fastapi import FastAPI, HTTPException, Depends, UploadFile, File, Form
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from sqlalchemy import create_engine, text, inspect
from sqlalchemy.orm import sessionmaker
from pydantic import BaseModel
from typing import List, Dict, Any, Optional
import os
from dotenv import load_dotenv
import json
import logging
from datetime import datetime
import asyncio
from concurrent.futures import ThreadPoolExecutor

from models.database import DatabaseManager
from models.document import DocumentProcessor
from models.query_engine import QueryEngine
from models.performance import PerformanceMonitor
from schemas import DatabaseConnection, QueryRequest, QueryResponse, DocumentUploadResponse

# Load environment variables
load_dotenv()

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Initialize FastAPI app
app = FastAPI(
    title="NLP Query Engine for Employee Data",
    description="AI-powered natural language query system for employee data and documents",
    version="1.0.0"
)

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000", "http://127.0.0.1:3000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Global instances
db_manager = DatabaseManager()
doc_processor = DocumentProcessor()
query_engine = QueryEngine()
performance_monitor = PerformanceMonitor()

# Thread pool for async operations
executor = ThreadPoolExecutor(max_workers=4)

@app.on_event("startup")
async def startup_event():
    """Initialize services on startup"""
    logger.info("Starting NLP Query Engine...")
    await query_engine.initialize()
    logger.info("Query engine initialized successfully")

@app.on_event("shutdown")
async def shutdown_event():
    """Cleanup on shutdown"""
    logger.info("Shutting down NLP Query Engine...")
    executor.shutdown(wait=True)

# Database connection endpoints
@app.post("/api/database/connect")
async def connect_database(connection: DatabaseConnection):
    """Connect to a database and discover schema"""
    try:
        start_time = datetime.now()
        
        # Validate connection
        engine = await db_manager.connect_database(connection)
        
        # Discover schema
        schema_info = await db_manager.discover_schema(engine)
        
        response_time = (datetime.now() - start_time).total_seconds()
        performance_monitor.record_operation("database_connect", response_time, True)
        
        return {
            "success": True,
            "message": "Database connected successfully",
            "schema": schema_info,
            "response_time": response_time
        }
        
    except Exception as e:
        logger.error(f"Database connection failed: {str(e)}")
        performance_monitor.record_operation("database_connect", 0, False)
        raise HTTPException(status_code=400, detail=str(e))

@app.get("/api/database/schema")
async def get_schema():
    """Get current database schema"""
    try:
        if not db_manager.current_engine:
            raise HTTPException(status_code=400, detail="No database connected")
        
        schema_info = await db_manager.discover_schema(db_manager.current_engine)
        return {"success": True, "schema": schema_info}
        
    except Exception as e:
        logger.error(f"Schema retrieval failed: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/api/database/disconnect")
async def disconnect_database():
    """Disconnect from current database"""
    try:
        await db_manager.disconnect()
        return {"success": True, "message": "Database disconnected successfully"}
        
    except Exception as e:
        logger.error(f"Database disconnection failed: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))

# Document processing endpoints
@app.post("/api/documents/upload", response_model=DocumentUploadResponse)
async def upload_documents(files: List[UploadFile] = File(...)):
    """Upload and process documents"""
    try:
        start_time = datetime.now()
        
        # Process documents
        results = []
        for file in files:
            if not file.filename:
                continue
                
            # Save file temporarily
            file_path = f"temp/{file.filename}"
            os.makedirs("temp", exist_ok=True)
            
            with open(file_path, "wb") as buffer:
                content = await file.read()
                buffer.write(content)
            
            # Process document
            result = await doc_processor.process_document(file_path, file.filename)
            results.append(result)
            
            # Clean up temp file
            os.remove(file_path)
        
        response_time = (datetime.now() - start_time).total_seconds()
        performance_monitor.record_operation("document_upload", response_time, True)
        
        return DocumentUploadResponse(
            success=True,
            message=f"Processed {len(results)} documents",
            documents=results,
            response_time=response_time
        )
        
    except Exception as e:
        logger.error(f"Document upload failed: {str(e)}")
        performance_monitor.record_operation("document_upload", 0, False)
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/api/documents")
async def get_documents():
    """Get list of processed documents"""
    try:
        documents = await doc_processor.get_documents()
        return {"success": True, "documents": documents}
        
    except Exception as e:
        logger.error(f"Document retrieval failed: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))

# Query processing endpoints
@app.post("/api/query", response_model=QueryResponse)
async def process_query(query_request: QueryRequest):
    """Process natural language query"""
    try:
        start_time = datetime.now()
        
        # Process query
        result = await query_engine.process_query(
            query_request.query,
            query_request.query_type,
            db_manager.current_engine if db_manager.current_engine else None
        )
        
        response_time = (datetime.now() - start_time).total_seconds()
        performance_monitor.record_operation("query_processing", response_time, True)
        
        return QueryResponse(
            success=True,
            query=query_request.query,
            query_type=result["query_type"],
            sql_query=result.get("sql_query"),
            results=result["results"],
            response_time=response_time,
            cached=result.get("cached", False)
        )
        
    except Exception as e:
        logger.error(f"Query processing failed: {str(e)}")
        performance_monitor.record_operation("query_processing", 0, False)
        raise HTTPException(status_code=400, detail=str(e))

@app.get("/api/query/history")
async def get_query_history():
    """Get query history"""
    try:
        history = await query_engine.get_query_history()
        return {"success": True, "history": history}
        
    except Exception as e:
        logger.error(f"Query history retrieval failed: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))

# Performance monitoring endpoints
@app.get("/api/performance/metrics")
async def get_performance_metrics():
    """Get performance metrics"""
    try:
        metrics = performance_monitor.get_metrics()
        return {"success": True, "metrics": metrics}
        
    except Exception as e:
        logger.error(f"Performance metrics retrieval failed: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/api/performance/dashboard")
async def get_performance_dashboard():
    """Get performance dashboard data"""
    try:
        dashboard_data = await performance_monitor.get_dashboard_data()
        return {"success": True, "dashboard": dashboard_data}
        
    except Exception as e:
        logger.error(f"Performance dashboard retrieval failed: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))

# Health check endpoint
@app.get("/api/health")
async def health_check():
    """Health check endpoint"""
    return {
        "status": "healthy",
        "timestamp": datetime.now().isoformat(),
        "version": "1.0.0"
    }

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
