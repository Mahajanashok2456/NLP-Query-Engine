from pydantic import BaseModel, Field
from typing import List, Dict, Any, Optional, Union
from enum import Enum

class QueryType(str, Enum):
    SQL = "sql"
    DOCUMENT = "document"
    HYBRID = "hybrid"

class DatabaseType(str, Enum):
    POSTGRESQL = "postgresql"
    MYSQL = "mysql"
    SQLITE = "sqlite"

class DatabaseConnection(BaseModel):
    db_type: DatabaseType
    host: str = Field(..., description="Database host")
    port: int = Field(..., description="Database port")
    database: str = Field(..., description="Database name")
    username: str = Field(..., description="Database username")
    password: str = Field(..., description="Database password")
    ssl_mode: Optional[str] = Field(None, description="SSL mode for connection")

class ColumnInfo(BaseModel):
    name: str
    type: str
    nullable: bool
    primary_key: bool = False
    foreign_key: Optional[str] = None

class TableInfo(BaseModel):
    name: str
    columns: List[ColumnInfo]
    row_count: Optional[int] = None

class SchemaInfo(BaseModel):
    tables: List[TableInfo]
    relationships: List[Dict[str, str]]

class QueryRequest(BaseModel):
    query: str = Field(..., description="Natural language query")
    query_type: Optional[QueryType] = Field(None, description="Type of query (auto-detect if not specified)")

class QueryResponse(BaseModel):
    success: bool
    query: str
    query_type: QueryType
    sql_query: Optional[str] = None
    results: Union[List[Dict[str, Any]], str, Dict[str, Any]]
    response_time: float
    cached: bool = False
    error: Optional[str] = None

class DocumentInfo(BaseModel):
    filename: str
    file_type: str
    size: int
    processed_at: str
    chunks_count: int
    status: str

class DocumentUploadResponse(BaseModel):
    success: bool
    message: str
    documents: List[DocumentInfo]
    response_time: float

class PerformanceMetrics(BaseModel):
    operation: str
    avg_response_time: float
    total_requests: int
    success_rate: float
    cache_hit_rate: Optional[float] = None

class DashboardData(BaseModel):
    metrics: List[PerformanceMetrics]
    recent_queries: List[Dict[str, Any]]
    system_status: Dict[str, Any]
    cache_stats: Dict[str, Any]

class ErrorResponse(BaseModel):
    success: bool = False
    error: str
    details: Optional[str] = None
