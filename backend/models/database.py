import asyncio
import logging
from typing import Dict, List, Any, Optional
from sqlalchemy import create_engine, text, inspect, MetaData
from sqlalchemy.orm import sessionmaker
from sqlalchemy.exc import SQLAlchemyError
import pandas as pd
from datetime import datetime

logger = logging.getLogger(__name__)

class DatabaseManager:
    def __init__(self):
        self.current_engine = None
        self.current_session = None
        self.schema_cache = {}
        self.connection_strings = {
            'postgresql': 'postgresql://{username}:{password}@{host}:{port}/{database}',
            'mysql': 'mysql+pymysql://{username}:{password}@{host}:{port}/{database}',
            'sqlite': 'sqlite:///{database}'
        }
    
    async def connect_database(self, connection_info) -> Any:
        """Connect to database and return engine"""
        try:
            # Build connection string
            if connection_info.db_type.value == 'sqlite':
                conn_str = f"sqlite:///{connection_info.database}"
            else:
                conn_str = self.connection_strings[connection_info.db_type.value].format(
                    username=connection_info.username,
                    password=connection_info.password,
                    host=connection_info.host,
                    port=connection_info.port,
                    database=connection_info.database
                )
            
            # Create engine
            engine = create_engine(
                conn_str,
                echo=False,
                pool_pre_ping=True,
                pool_recycle=3600
            )
            
            # Test connection
            with engine.connect() as conn:
                conn.execute(text("SELECT 1"))
            
            # Store current connection
            self.current_engine = engine
            self.current_session = sessionmaker(bind=engine)()
            
            logger.info(f"Successfully connected to {connection_info.db_type.value} database")
            return engine
            
        except SQLAlchemyError as e:
            logger.error(f"Database connection failed: {str(e)}")
            raise Exception(f"Failed to connect to database: {str(e)}")
    
    async def discover_schema(self, engine) -> Dict[str, Any]:
        """Discover database schema"""
        try:
            if not engine:
                raise Exception("No database connection available")
            
            # Check cache first
            cache_key = str(engine.url)
            if cache_key in self.schema_cache:
                logger.info("Returning cached schema")
                return self.schema_cache[cache_key]
            
            inspector = inspect(engine)
            metadata = MetaData()
            metadata.reflect(bind=engine)
            
            tables_info = []
            relationships = []
            
            # Get table information
            for table_name in inspector.get_table_names():
                columns_info = []
                
                # Get column information
                for column in inspector.get_columns(table_name):
                    column_info = {
                        'name': column['name'],
                        'type': str(column['type']),
                        'nullable': column['nullable'],
                        'primary_key': False,
                        'foreign_key': None
                    }
                    columns_info.append(column_info)
                
                # Get primary keys
                pk_columns = inspector.get_pk_constraint(table_name)['constrained_columns']
                for col_info in columns_info:
                    if col_info['name'] in pk_columns:
                        col_info['primary_key'] = True
                
                # Get foreign keys
                fks = inspector.get_foreign_keys(table_name)
                for fk in fks:
                    for col_info in columns_info:
                        if col_info['name'] in fk['constrained_columns']:
                            col_info['foreign_key'] = fk['referred_table']
                    
                    relationships.append({
                        'from_table': table_name,
                        'from_column': fk['constrained_columns'][0],
                        'to_table': fk['referred_table'],
                        'to_column': fk['referred_columns'][0]
                    })
                
                # Get row count
                try:
                    with engine.connect() as conn:
                        result = conn.execute(text(f"SELECT COUNT(*) FROM {table_name}"))
                        row_count = result.scalar()
                except:
                    row_count = None
                
                table_info = {
                    'name': table_name,
                    'columns': columns_info,
                    'row_count': row_count
                }
                tables_info.append(table_info)
            
            schema_info = {
                'tables': tables_info,
                'relationships': relationships,
                'discovered_at': datetime.now().isoformat()
            }
            
            # Cache schema
            self.schema_cache[cache_key] = schema_info
            
            logger.info(f"Discovered schema for {len(tables_info)} tables")
            return schema_info
            
        except Exception as e:
            logger.error(f"Schema discovery failed: {str(e)}")
            raise Exception(f"Failed to discover schema: {str(e)}")
    
    async def execute_query(self, query: str, limit: int = 1000) -> List[Dict[str, Any]]:
        """Execute SQL query safely"""
        try:
            if not self.current_engine:
                raise Exception("No database connection available")
            
            # Add LIMIT clause if not present for safety
            if 'LIMIT' not in query.upper() and 'SELECT' in query.upper():
                query = f"{query.rstrip(';')} LIMIT {limit}"
            
            with self.current_engine.connect() as conn:
                result = conn.execute(text(query))
                
                # Convert to list of dictionaries
                columns = result.keys()
                rows = result.fetchall()
                
                results = []
                for row in rows:
                    row_dict = {}
                    for i, col in enumerate(columns):
                        value = row[i]
                        # Convert datetime and other non-JSON serializable objects
                        if hasattr(value, 'isoformat'):
                            value = value.isoformat()
                        row_dict[col] = value
                    results.append(row_dict)
                
                logger.info(f"Query executed successfully, returned {len(results)} rows")
                return results
                
        except Exception as e:
            logger.error(f"Query execution failed: {str(e)}")
            raise Exception(f"Query execution failed: {str(e)}")
    
    async def get_table_sample(self, table_name: str, limit: int = 10) -> List[Dict[str, Any]]:
        """Get sample data from a table"""
        try:
            query = f"SELECT * FROM {table_name} LIMIT {limit}"
            return await self.execute_query(query, limit)
        except Exception as e:
            logger.error(f"Failed to get table sample: {str(e)}")
            raise Exception(f"Failed to get sample data: {str(e)}")
    
    async def disconnect(self):
        """Disconnect from current database"""
        try:
            if self.current_session:
                self.current_session.close()
            
            if self.current_engine:
                self.current_engine.dispose()
            
            self.current_engine = None
            self.current_session = None
            
            logger.info("Database disconnected successfully")
            
        except Exception as e:
            logger.error(f"Database disconnection failed: {str(e)}")
            raise Exception(f"Failed to disconnect: {str(e)}")
    
    def get_connection_status(self) -> Dict[str, Any]:
        """Get current connection status"""
        return {
            'connected': self.current_engine is not None,
            'engine_url': str(self.current_engine.url) if self.current_engine else None,
            'schema_cached': len(self.schema_cache) > 0
        }
