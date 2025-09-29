import asyncio
import logging
from typing import Dict, List, Any, Optional, Tuple
import re
import json
from datetime import datetime
import hashlib

# ML libraries for query processing
from transformers import pipeline, AutoTokenizer, AutoModelForSequenceClassification
import torch

logger = logging.getLogger(__name__)

class QueryEngine:
    def __init__(self):
        self.query_classifier = None
        self.sql_generator = None
        self.schema_mapping = {}
        self.query_history = []
        self.query_cache = {}
        self.cache_ttl = 3600  # 1 hour
        
    async def initialize(self):
        """Initialize the query engine"""
        try:
            # Initialize query classification model
            self.query_classifier = pipeline(
                "text-classification",
                model="facebook/bart-large-mnli",
                device=0 if torch.cuda.is_available() else -1
            )
            
            # Load schema mapping patterns
            self._load_schema_mappings()
            
            logger.info("Query engine initialized successfully")
            
        except Exception as e:
            logger.error(f"Query engine initialization failed: {str(e)}")
            raise Exception(f"Failed to initialize query engine: {str(e)}")
    
    def _load_schema_mappings(self):
        """Load common schema mappings for query translation"""
        self.schema_mapping = {
            # Employee-related terms
            "salary": ["compensation", "pay", "wage", "income", "earnings"],
            "employee": ["staff", "worker", "personnel", "team member"],
            "department": ["dept", "division", "unit", "team", "group"],
            "manager": ["supervisor", "lead", "head", "boss"],
            "hire_date": ["start_date", "joining_date", "employment_date"],
            "position": ["job_title", "role", "title", "designation"],
            "location": ["office", "site", "workplace", "branch"],
            
            # Common SQL patterns
            "how many": "COUNT",
            "total": "SUM",
            "average": "AVG",
            "maximum": "MAX",
            "minimum": "MIN",
            "highest": "MAX",
            "lowest": "MIN",
            "top": "ORDER BY ... DESC LIMIT",
            "bottom": "ORDER BY ... ASC LIMIT",
            
            # Time-based queries
            "this year": "YEAR(CURRENT_DATE)",
            "last year": "YEAR(CURRENT_DATE) - 1",
            "this month": "MONTH(CURRENT_DATE)",
            "last month": "MONTH(CURRENT_DATE) - 1",
            "recent": "ORDER BY ... DESC",
            "newest": "ORDER BY ... DESC",
            "oldest": "ORDER BY ... ASC"
        }
    
    async def classify_query(self, query: str) -> str:
        """Classify query type (SQL, document, or hybrid)"""
        try:
            # Define classification labels
            labels = [
                "database query requiring SQL generation",
                "document search query",
                "hybrid query needing both database and document search"
            ]
            
            # Use the classifier to determine query type
            result = self.query_classifier(query, labels)
            
            # Map classification result to query type
            classification = result[0]['label'].lower()
            
            if 'database' in classification or 'sql' in classification:
                return 'sql'
            elif 'document' in classification and 'database' not in classification:
                return 'document'
            else:
                return 'hybrid'
                
        except Exception as e:
            logger.error(f"Query classification failed: {str(e)}")
            # Fallback classification based on keywords
            return self._fallback_classification(query)
    
    def _fallback_classification(self, query: str) -> str:
        """Fallback classification based on keywords"""
        query_lower = query.lower()
        
        # Database-related keywords
        db_keywords = ['table', 'column', 'database', 'sql', 'select', 'where', 'join', 'count', 'sum', 'avg']
        doc_keywords = ['document', 'file', 'pdf', 'text', 'content', 'search', 'find in']
        
        db_score = sum(1 for keyword in db_keywords if keyword in query_lower)
        doc_score = sum(1 for keyword in doc_keywords if keyword in query_lower)
        
        if db_score > doc_score and db_score > 0:
            return 'sql'
        elif doc_score > 0:
            return 'document'
        else:
            return 'hybrid'
    
    async def generate_sql(self, query: str, schema: Dict[str, Any]) -> str:
        """Generate SQL query from natural language"""
        try:
            query_lower = query.lower()
            
            # Extract entities and intent
            entities = self._extract_entities(query, schema)
            intent = self._extract_intent(query)
            
            # Build SQL query based on intent and entities
            sql = self._build_sql_query(intent, entities, schema)
            
            logger.info(f"Generated SQL: {sql}")
            return sql
            
        except Exception as e:
            logger.error(f"SQL generation failed: {str(e)}")
            raise Exception(f"Failed to generate SQL: {str(e)}")
    
    def _extract_entities(self, query: str, schema: Dict[str, Any]) -> Dict[str, Any]:
        """Extract entities from query and map to schema"""
        entities = {
            'tables': [],
            'columns': [],
            'conditions': [],
            'aggregations': [],
            'ordering': []
        }
        
        query_lower = query.lower()
        
        # Map query terms to schema
        for table_info in schema.get('tables', []):
            table_name = table_info['name'].lower()
            
            # Check if table is mentioned
            if table_name in query_lower:
                entities['tables'].append(table_info['name'])
            
            # Check columns
            for column in table_info['columns']:
                column_name = column['name'].lower()
                
                # Direct column match
                if column_name in query_lower:
                    entities['columns'].append({
                        'name': column['name'],
                        'table': table_info['name'],
                        'type': column['type']
                    })
                
                # Synonym matching
                for synonym in self.schema_mapping.get(column_name, []):
                    if synonym in query_lower:
                        entities['columns'].append({
                            'name': column['name'],
                            'table': table_info['name'],
                            'type': column['type']
                        })
                        break
        
        # Extract conditions
        conditions = self._extract_conditions(query, entities['columns'])
        entities['conditions'] = conditions
        
        # Extract aggregations
        aggregations = self._extract_aggregations(query)
        entities['aggregations'] = aggregations
        
        return entities
    
    def _extract_intent(self, query: str) -> str:
        """Extract query intent"""
        query_lower = query.lower()
        
        if any(word in query_lower for word in ['how many', 'count', 'number of']):
            return 'count'
        elif any(word in query_lower for word in ['total', 'sum']):
            return 'sum'
        elif any(word in query_lower for word in ['average', 'mean']):
            return 'avg'
        elif any(word in query_lower for word in ['highest', 'maximum', 'max', 'top']):
            return 'max'
        elif any(word in query_lower for word in ['lowest', 'minimum', 'min', 'bottom']):
            return 'min'
        elif any(word in query_lower for word in ['list', 'show', 'display', 'get']):
            return 'select'
        else:
            return 'select'
    
    def _extract_conditions(self, query: str, columns: List[Dict]) -> List[Dict]:
        """Extract WHERE conditions from query"""
        conditions = []
        
        # Simple pattern matching for common conditions
        patterns = [
            (r'where\s+(\w+)\s*=\s*[\'"]([^\'"]+)[\'"]', 'equals'),
            (r'where\s+(\w+)\s*>\s*(\d+)', 'greater_than'),
            (r'where\s+(\w+)\s*<\s*(\d+)', 'less_than'),
            (r'where\s+(\w+)\s*like\s*[\'"]([^\'"]+)[\'"]', 'like'),
            (r'(\w+)\s*=\s*[\'"]([^\'"]+)[\'"]', 'equals'),
            (r'(\w+)\s*>\s*(\d+)', 'greater_than'),
            (r'(\w+)\s*<\s*(\d+)', 'less_than'),
        ]
        
        for pattern, condition_type in patterns:
            matches = re.finditer(pattern, query, re.IGNORECASE)
            for match in matches:
                column_name = match.group(1)
                value = match.group(2)
                
                # Find matching column
                for col in columns:
                    if col['name'].lower() == column_name.lower():
                        conditions.append({
                            'column': col['name'],
                            'table': col['table'],
                            'operator': condition_type,
                            'value': value
                        })
                        break
        
        return conditions
    
    def _extract_aggregations(self, query: str) -> List[str]:
        """Extract aggregation functions from query"""
        aggregations = []
        query_lower = query.lower()
        
        if 'count' in query_lower or 'how many' in query_lower:
            aggregations.append('COUNT(*)')
        if 'sum' in query_lower or 'total' in query_lower:
            aggregations.append('SUM')
        if 'average' in query_lower or 'avg' in query_lower:
            aggregations.append('AVG')
        if 'maximum' in query_lower or 'max' in query_lower:
            aggregations.append('MAX')
        if 'minimum' in query_lower or 'min' in query_lower:
            aggregations.append('MIN')
        
        return aggregations
    
    def _build_sql_query(self, intent: str, entities: Dict, schema: Dict) -> str:
        """Build SQL query from intent and entities"""
        sql_parts = []
        
        # SELECT clause
        if entities['aggregations']:
            select_clause = ', '.join(entities['aggregations'])
        elif entities['columns']:
            select_clause = ', '.join([f"{col['table']}.{col['name']}" for col in entities['columns']])
        else:
            select_clause = "*"
        
        sql_parts.append(f"SELECT {select_clause}")
        
        # FROM clause
        if entities['tables']:
            from_clause = ', '.join(entities['tables'])
        else:
            # Use first table if no table specified
            from_clause = schema['tables'][0]['name']
        
        sql_parts.append(f"FROM {from_clause}")
        
        # WHERE clause
        if entities['conditions']:
            where_conditions = []
            for condition in entities['conditions']:
                if condition['operator'] == 'equals':
                    where_conditions.append(f"{condition['table']}.{condition['column']} = '{condition['value']}'")
                elif condition['operator'] == 'greater_than':
                    where_conditions.append(f"{condition['table']}.{condition['column']} > {condition['value']}")
                elif condition['operator'] == 'less_than':
                    where_conditions.append(f"{condition['table']}.{condition['column']} < {condition['value']}")
            
            if where_conditions:
                sql_parts.append(f"WHERE {' AND '.join(where_conditions)}")
        
        # ORDER BY clause
        if 'top' in intent or 'highest' in intent:
            sql_parts.append("ORDER BY 1 DESC")
        elif 'bottom' in intent or 'lowest' in intent:
            sql_parts.append("ORDER BY 1 ASC")
        
        # LIMIT clause
        sql_parts.append("LIMIT 100")
        
        return ' '.join(sql_parts)
    
    async def process_query(self, query: str, query_type: Optional[str] = None, db_engine=None) -> Dict[str, Any]:
        """Process a natural language query"""
        try:
            start_time = datetime.now()
            
            # Check cache first
            cache_key = hashlib.md5(query.encode()).hexdigest()
            if cache_key in self.query_cache:
                cached_result = self.query_cache[cache_key]
                if (datetime.now() - cached_result['timestamp']).seconds < self.cache_ttl:
                    logger.info("Returning cached query result")
                    return {**cached_result['result'], 'cached': True}
            
            # Classify query if type not specified
            if not query_type:
                query_type = await self.classify_query(query)
            
            result = {
                'query_type': query_type,
                'results': None,
                'sql_query': None
            }
            
            # Process based on query type
            if query_type == 'sql' and db_engine:
                # Generate and execute SQL
                from .database import DatabaseManager
                db_manager = DatabaseManager()
                db_manager.current_engine = db_engine
                
                schema = await db_manager.discover_schema(db_engine)
                sql_query = await self.generate_sql(query, schema)
                
                results = await db_manager.execute_query(sql_query)
                result['sql_query'] = sql_query
                result['results'] = results
                
            elif query_type == 'document':
                # Search documents
                from .document import DocumentProcessor
                doc_processor = DocumentProcessor()
                await doc_processor.initialize()
                
                results = await doc_processor.search_documents(query)
                result['results'] = results
                
            elif query_type == 'hybrid':
                # Process both database and document queries
                combined_results = {}
                
                if db_engine:
                    from .database import DatabaseManager
                    db_manager = DatabaseManager()
                    db_manager.current_engine = db_engine
                    
                    schema = await db_manager.discover_schema(db_engine)
                    sql_query = await self.generate_sql(query, schema)
                    db_results = await db_manager.execute_query(sql_query)
                    
                    combined_results['database'] = db_results
                    result['sql_query'] = sql_query
                
                from .document import DocumentProcessor
                doc_processor = DocumentProcessor()
                await doc_processor.initialize()
                
                doc_results = await doc_processor.search_documents(query)
                combined_results['documents'] = doc_results
                
                result['results'] = combined_results
            
            # Cache result
            self.query_cache[cache_key] = {
                'result': result,
                'timestamp': datetime.now()
            }
            
            # Add to history
            self.query_history.append({
                'query': query,
                'query_type': query_type,
                'timestamp': datetime.now().isoformat(),
                'response_time': (datetime.now() - start_time).total_seconds()
            })
            
            # Keep only last 100 queries in history
            if len(self.query_history) > 100:
                self.query_history = self.query_history[-100:]
            
            return result
            
        except Exception as e:
            logger.error(f"Query processing failed: {str(e)}")
            raise Exception(f"Failed to process query: {str(e)}")
    
    async def get_query_history(self) -> List[Dict[str, Any]]:
        """Get query history"""
        return self.query_history
    
    def clear_cache(self):
        """Clear query cache"""
        self.query_cache.clear()
        logger.info("Query cache cleared")
    
    def get_cache_stats(self) -> Dict[str, Any]:
        """Get cache statistics"""
        return {
            'cache_size': len(self.query_cache),
            'cache_ttl': self.cache_ttl,
            'history_size': len(self.query_history)
        }
