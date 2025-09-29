from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import List, Dict, Any, Optional
from contextlib import asynccontextmanager
import json
import sqlite3
import os
from datetime import datetime

# Global variables
db_path = "demo.db"
sample_data_created = False

def create_sample_database():
    """Create a sample SQLite database with employee data"""
    global sample_data_created
    
    if sample_data_created:
        return
    
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()
    
    # Create departments table
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS departments (
            id INTEGER PRIMARY KEY,
            name TEXT NOT NULL,
            description TEXT,
            budget REAL,
            location TEXT
        )
    ''')
    
    # Create employees table
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS employees (
            id INTEGER PRIMARY KEY,
            employee_id TEXT UNIQUE NOT NULL,
            first_name TEXT NOT NULL,
            last_name TEXT NOT NULL,
            email TEXT UNIQUE NOT NULL,
            phone TEXT,
            hire_date TEXT NOT NULL,
            department_id INTEGER,
            position TEXT,
            salary REAL,
            manager_id INTEGER,
            location TEXT,
            status TEXT DEFAULT 'active',
            FOREIGN KEY (department_id) REFERENCES departments(id),
            FOREIGN KEY (manager_id) REFERENCES employees(id)
        )
    ''')
    
    # Insert sample departments
    departments = [
        (1, 'Human Resources', 'Human resources and employee management', 500000.00, 'New York'),
        (2, 'Information Technology', 'IT infrastructure and software development', 2000000.00, 'San Francisco'),
        (3, 'Marketing', 'Marketing and brand management', 800000.00, 'Chicago'),
        (4, 'Sales', 'Sales and customer acquisition', 1200000.00, 'Los Angeles'),
        (5, 'Finance', 'Financial management and accounting', 600000.00, 'New York'),
        (6, 'Operations', 'Operations and process management', 900000.00, 'Houston')
    ]
    
    cursor.executemany('INSERT OR IGNORE INTO departments VALUES (?, ?, ?, ?, ?)', departments)
    
    # Insert sample employees
    employees = [
        (1, 'EMP001', 'John', 'Doe', 'john.doe@company.com', '555-0101', '2020-01-15', 2, 'Senior Software Engineer', 95000.00, None, 'San Francisco', 'active'),
        (2, 'EMP002', 'Jane', 'Smith', 'jane.smith@company.com', '555-0102', '2019-03-22', 1, 'HR Manager', 85000.00, None, 'New York', 'active'),
        (3, 'EMP003', 'Mike', 'Johnson', 'mike.johnson@company.com', '555-0103', '2021-06-10', 4, 'Sales Representative', 70000.00, None, 'Los Angeles', 'active'),
        (4, 'EMP004', 'Sarah', 'Wilson', 'sarah.wilson@company.com', '555-0104', '2020-09-05', 3, 'Marketing Specialist', 65000.00, None, 'Chicago', 'active'),
        (5, 'EMP005', 'David', 'Brown', 'david.brown@company.com', '555-0105', '2018-11-12', 5, 'Financial Analyst', 75000.00, None, 'New York', 'active'),
        (6, 'EMP006', 'Lisa', 'Davis', 'lisa.davis@company.com', '555-0106', '2022-02-28', 2, 'Software Developer', 80000.00, 1, 'San Francisco', 'active'),
        (7, 'EMP007', 'Tom', 'Miller', 'tom.miller@company.com', '555-0107', '2021-04-18', 6, 'Operations Manager', 90000.00, None, 'Houston', 'active'),
        (8, 'EMP008', 'Amy', 'Garcia', 'amy.garcia@company.com', '555-0108', '2020-07-30', 3, 'Content Manager', 60000.00, None, 'Chicago', 'active'),
        (9, 'EMP009', 'Chris', 'Martinez', 'chris.martinez@company.com', '555-0109', '2019-12-03', 4, 'Account Executive', 78000.00, None, 'Los Angeles', 'active'),
        (10, 'EMP010', 'Emma', 'Anderson', 'emma.anderson@company.com', '555-0110', '2021-08-14', 1, 'HR Specialist', 55000.00, 2, 'New York', 'active')
    ]
    
    cursor.executemany('INSERT OR IGNORE INTO employees VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)', employees)
    
    conn.commit()
    conn.close()
    sample_data_created = True

@asynccontextmanager
async def lifespan(app: FastAPI):
    # Startup
    create_sample_database()
    yield
    # Shutdown
    pass

# Initialize FastAPI app
app = FastAPI(
    title="NLP Query Engine Demo",
    description="Demo version of NLP Query Engine for Employee Data",
    version="1.0.0",
    lifespan=lifespan
)

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000", "http://127.0.0.1:3000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Pydantic models
class DatabaseConnection(BaseModel):
    db_type: str = "sqlite"
    host: str = "localhost"
    port: int = 5432
    database: str = "demo.db"
    username: str = "demo"
    password: str = "demo"

class QueryRequest(BaseModel):
    query: str
    query_type: Optional[str] = None

class QueryResponse(BaseModel):
    success: bool
    query: str
    query_type: str
    sql_query: Optional[str] = None
    results: Any
    response_time: float
    cached: bool = False

def classify_query(query: str) -> str:
    """Simple query classification based on keywords"""
    query_lower = query.lower()
    
    # Document-related keywords
    doc_keywords = ['document', 'file', 'pdf', 'text', 'content', 'search', 'find in']
    
    # Database-related keywords
    db_keywords = ['table', 'column', 'database', 'sql', 'select', 'where', 'join', 'count', 'sum', 'avg', 'how many', 'show me', 'list']
    
    doc_score = sum(1 for keyword in doc_keywords if keyword in query_lower)
    db_score = sum(1 for keyword in db_keywords if keyword in query_lower)
    
    if doc_score > 0 and db_score == 0:
        return 'document'
    elif db_score > 0:
        return 'sql'
    else:
        return 'hybrid'

def generate_sql(query: str) -> str:
    """Generate SQL query from natural language (simplified)"""
    query_lower = query.lower()
    
    # Simple pattern matching
    if 'how many' in query_lower or 'count' in query_lower:
        if 'department' in query_lower:
            if 'it' in query_lower or 'information technology' in query_lower:
                return "SELECT COUNT(*) as count FROM employees e JOIN departments d ON e.department_id = d.id WHERE d.name = 'Information Technology'"
            else:
                return "SELECT d.name as department, COUNT(*) as count FROM employees e JOIN departments d ON e.department_id = d.id GROUP BY d.name"
        else:
            return "SELECT COUNT(*) as count FROM employees"
    
    elif 'salary' in query_lower and ('above' in query_lower or 'more than' in query_lower):
        # Extract number from query
        import re
        numbers = re.findall(r'\d+', query)
        if numbers:
            salary = numbers[0]
            return f"SELECT * FROM employees WHERE salary > {salary}"
        else:
            return "SELECT * FROM employees ORDER BY salary DESC LIMIT 10"
    
    elif 'average' in query_lower and 'salary' in query_lower:
        if 'department' in query_lower:
            return "SELECT d.name as department, AVG(e.salary) as avg_salary FROM employees e JOIN departments d ON e.department_id = d.id GROUP BY d.name"
        else:
            return "SELECT AVG(salary) as avg_salary FROM employees"
    
    elif 'show' in query_lower or 'list' in query_lower or 'display' in query_lower:
        return "SELECT e.first_name, e.last_name, e.position, e.salary, d.name as department FROM employees e JOIN departments d ON e.department_id = d.id LIMIT 20"
    
    else:
        return "SELECT * FROM employees LIMIT 10"

def execute_sql(sql_query: str) -> List[Dict[str, Any]]:
    """Execute SQL query and return results"""
    try:
        conn = sqlite3.connect(db_path)
        conn.row_factory = sqlite3.Row
        cursor = conn.cursor()
        
        cursor.execute(sql_query)
        rows = cursor.fetchall()
        
        results = []
        for row in rows:
            results.append(dict(row))
        
        conn.close()
        return results
        
    except Exception as e:
        raise HTTPException(status_code=400, detail=f"SQL execution error: {str(e)}")

@app.get("/api/health")
async def health_check():
    """Health check endpoint"""
    return {
        "status": "healthy",
        "timestamp": datetime.now().isoformat(),
        "version": "1.0.0-demo"
    }

@app.post("/api/database/connect")
async def connect_database(connection: DatabaseConnection):
    """Connect to database (demo version always succeeds)"""
    return {
        "success": True,
        "message": "Connected to demo SQLite database",
        "schema": {
            "tables": [
                {
                    "name": "employees",
                    "columns": [
                        {"name": "id", "type": "INTEGER", "nullable": False, "primary_key": True},
                        {"name": "employee_id", "type": "TEXT", "nullable": False},
                        {"name": "first_name", "type": "TEXT", "nullable": False},
                        {"name": "last_name", "type": "TEXT", "nullable": False},
                        {"name": "email", "type": "TEXT", "nullable": False},
                        {"name": "position", "type": "TEXT", "nullable": True},
                        {"name": "salary", "type": "REAL", "nullable": True},
                        {"name": "department_id", "type": "INTEGER", "nullable": True}
                    ],
                    "row_count": 10
                },
                {
                    "name": "departments",
                    "columns": [
                        {"name": "id", "type": "INTEGER", "nullable": False, "primary_key": True},
                        {"name": "name", "type": "TEXT", "nullable": False},
                        {"name": "description", "type": "TEXT", "nullable": True},
                        {"name": "budget", "type": "REAL", "nullable": True},
                        {"name": "location", "type": "TEXT", "nullable": True}
                    ],
                    "row_count": 6
                }
            ],
            "relationships": [
                {"from_table": "employees", "from_column": "department_id", "to_table": "departments", "to_column": "id"}
            ]
        },
        "response_time": 0.1
    }

@app.get("/api/database/schema")
async def get_schema():
    """Get database schema"""
    return {
        "success": True,
        "schema": {
            "tables": [
                {
                    "name": "employees",
                    "columns": [
                        {"name": "id", "type": "INTEGER", "nullable": False, "primary_key": True},
                        {"name": "employee_id", "type": "TEXT", "nullable": False},
                        {"name": "first_name", "type": "TEXT", "nullable": False},
                        {"name": "last_name", "type": "TEXT", "nullable": False},
                        {"name": "email", "type": "TEXT", "nullable": False},
                        {"name": "position", "type": "TEXT", "nullable": True},
                        {"name": "salary", "type": "REAL", "nullable": True},
                        {"name": "department_id", "type": "INTEGER", "nullable": True}
                    ],
                    "row_count": 10
                },
                {
                    "name": "departments",
                    "columns": [
                        {"name": "id", "type": "INTEGER", "nullable": False, "primary_key": True},
                        {"name": "name", "type": "TEXT", "nullable": False},
                        {"name": "description", "type": "TEXT", "nullable": True},
                        {"name": "budget", "type": "REAL", "nullable": True},
                        {"name": "location", "type": "TEXT", "nullable": True}
                    ],
                    "row_count": 6
                }
            ],
            "relationships": [
                {"from_table": "employees", "from_column": "department_id", "to_table": "departments", "to_column": "id"}
            ]
        }
    }

@app.post("/api/query", response_model=QueryResponse)
async def process_query(query_request: QueryRequest):
    """Process natural language query"""
    start_time = datetime.now()
    
    try:
        # Classify query
        query_type = classify_query(query_request.query)
        
        if query_type == 'sql':
            # Generate and execute SQL
            sql_query = generate_sql(query_request.query)
            results = execute_sql(sql_query)
            
            response_time = (datetime.now() - start_time).total_seconds()
            
            return QueryResponse(
                success=True,
                query=query_request.query,
                query_type=query_type,
                sql_query=sql_query,
                results=results,
                response_time=response_time,
                cached=False
            )
        
        elif query_type == 'document':
            # Mock document search results
            response_time = (datetime.now() - start_time).total_seconds()
            
            return QueryResponse(
                success=True,
                query=query_request.query,
                query_type=query_type,
                sql_query=None,
                results=[
                    {
                        "document": "employee_handbook.pdf",
                        "chunk_text": "This is a sample document chunk related to your query.",
                        "similarity_score": 0.85,
                        "chunk_index": 1
                    }
                ],
                response_time=response_time,
                cached=False
            )
        
        else:  # hybrid
            # Combine SQL and document results
            sql_query = generate_sql(query_request.query)
            sql_results = execute_sql(sql_query)
            
            response_time = (datetime.now() - start_time).total_seconds()
            
            return QueryResponse(
                success=True,
                query=query_request.query,
                query_type=query_type,
                sql_query=sql_query,
                results={
                    "database": sql_results,
                    "documents": [
                        {
                            "document": "hr_policies.pdf",
                            "chunk_text": "Sample document content related to your query.",
                            "similarity_score": 0.75,
                            "chunk_index": 1
                        }
                    ]
                },
                response_time=response_time,
                cached=False
            )
    
    except Exception as e:
        response_time = (datetime.now() - start_time).total_seconds()
        return QueryResponse(
            success=False,
            query=query_request.query,
            query_type="error",
            sql_query=None,
            results=f"Error processing query: {str(e)}",
            response_time=response_time,
            cached=False
        )

@app.get("/api/query/history")
async def get_query_history():
    """Get query history (mock data)"""
    return {
        "success": True,
        "history": [
            {
                "query": "How many employees are in the IT department?",
                "query_type": "sql",
                "timestamp": datetime.now().isoformat(),
                "response_time": 0.15
            },
            {
                "query": "Show me employees with salary above 80000",
                "query_type": "sql",
                "timestamp": datetime.now().isoformat(),
                "response_time": 0.12
            }
        ]
    }

@app.get("/api/performance/metrics")
async def get_performance_metrics():
    """Get performance metrics (mock data)"""
    return {
        "success": True,
        "metrics": {
            "query_processing": {
                "total_requests": 25,
                "successful_requests": 24,
                "failed_requests": 1,
                "success_rate": 96.0,
                "avg_response_time": 0.18,
                "min_response_time": 0.05,
                "max_response_time": 0.45,
                "median_response_time": 0.15,
                "p95_response_time": 0.35,
                "p99_response_time": 0.42
            },
            "overall": {
                "total_operations": 25,
                "total_errors": 1,
                "uptime_seconds": 3600,
                "avg_response_time": 0.18,
                "p95_response_time": 0.35,
                "p99_response_time": 0.42,
                "cache_hit_rate": 0.0
            }
        }
    }

@app.get("/api/performance/dashboard")
async def get_performance_dashboard():
    """Get performance dashboard data (mock data)"""
    return {
        "success": True,
        "dashboard": {
            "metrics": {
                "query_processing": {
                    "total_requests": 25,
                    "successful_requests": 24,
                    "failed_requests": 1,
                    "success_rate": 96.0,
                    "avg_response_time": 0.18,
                    "min_response_time": 0.05,
                    "max_response_time": 0.45,
                    "median_response_time": 0.15,
                    "p95_response_time": 0.35,
                    "p99_response_time": 0.42
                },
                "overall": {
                    "total_operations": 25,
                    "total_errors": 1,
                    "uptime_seconds": 3600,
                    "avg_response_time": 0.18,
                    "p95_response_time": 0.35,
                    "p99_response_time": 0.42,
                    "cache_hit_rate": 0.0
                }
            },
            "recent_operations": [
                {
                    "operation": "query_processing",
                    "response_time": 0.15,
                    "success": True,
                    "timestamp": datetime.now().isoformat()
                }
            ],
            "system_status": {
                "status": "healthy",
                "uptime": 3600,
                "active_connections": 1,
                "memory_usage": {"rss": 50.2, "vms": 120.5, "percent": 2.1},
                "cpu_usage": 5.2
            },
            "cache_stats": {
                "hits": 0,
                "misses": 25,
                "total_requests": 25
            },
            "performance_trends": [
                {
                    "hour": "00:00",
                    "timestamp": datetime.now().isoformat(),
                    "avg_response_time": 0.18,
                    "success_rate": 96.0,
                    "operation_count": 25
                }
            ],
            "alerts": []
        }
    }

if __name__ == "__main__":
    import uvicorn
    print("Starting NLP Query Engine Demo...")
    print("Sample employee database will be created automatically")
    print("API will be available at: http://localhost:8000")
    print("API documentation at: http://localhost:8000/docs")
    print("\nTry these example queries:")
    print("  • 'How many employees are in the IT department?'")
    print("  • 'Show me employees with salary above 80000'")
    print("  • 'What is the average salary by department?'")
    print("  • 'List all employees'")
    print("\n" + "="*60)
    
    uvicorn.run(app, host="0.0.0.0", port=8000)