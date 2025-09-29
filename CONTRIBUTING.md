# Contributing to NLP Query Engine

Thank you for your interest in contributing to the NLP Query Engine! This document provides guidelines and information for contributors.

## 🚀 Getting Started

### Prerequisites

- Python 3.9+
- Node.js 16+
- Docker and Docker Compose
- Git

### Development Setup

1. **Fork and Clone**
   ```bash
   git clone https://github.com/your-username/nlp-query-engine.git
   cd nlp-query-engine
   ```

2. **Install Dependencies**
   ```bash
   # Backend
   pip install -r requirements.txt
   pip install -r requirements-dev.txt  # Development dependencies
   
   # Frontend
   cd frontend
   npm install
   ```

3. **Environment Setup**
   ```bash
   cp env.example .env
   # Edit .env with your development configuration
   ```

4. **Start Development Environment**
   ```bash
   # Start database
   docker-compose up -d postgres redis
   
   # Start backend (in one terminal)
   cd backend
   uvicorn main:app --reload --host 0.0.0.0 --port 8000
   
   # Start frontend (in another terminal)
   cd frontend
   npm start
   ```

## 📝 Development Guidelines

### Code Style

#### Python (Backend)
- Follow [PEP 8](https://www.python.org/dev/peps/pep-0008/)
- Use type hints for function parameters and return values
- Maximum line length: 88 characters (Black formatter)
- Use meaningful variable and function names

```python
# Good
def process_document(file_path: str) -> Dict[str, Any]:
    """Process a document and return metadata."""
    pass

# Bad
def proc_doc(fp):
    pass
```

#### JavaScript/React (Frontend)
- Follow [Airbnb JavaScript Style Guide](https://github.com/airbnb/javascript)
- Use functional components with hooks
- Use TypeScript for new components (when possible)
- Maximum line length: 100 characters

```javascript
// Good
const DocumentUploader = ({ onUpload }) => {
  const [loading, setLoading] = useState(false);
  
  const handleUpload = useCallback(async (files) => {
    setLoading(true);
    try {
      await onUpload(files);
    } finally {
      setLoading(false);
    }
  }, [onUpload]);
  
  return (
    <div>
      {/* Component JSX */}
    </div>
  );
};

// Bad
const DocumentUploader = ({ onUpload }) => {
  const [loading, setLoading] = useState(false);
  return <div>{/* Component JSX */}</div>;
};
```

### Commit Messages

Use [Conventional Commits](https://www.conventionalcommits.org/) format:

```
type(scope): description

[optional body]

[optional footer]
```

Types:
- `feat`: New feature
- `fix`: Bug fix
- `docs`: Documentation changes
- `style`: Code style changes (formatting, etc.)
- `refactor`: Code refactoring
- `test`: Adding or updating tests
- `chore`: Maintenance tasks

Examples:
```
feat(query): add support for MySQL databases
fix(ui): resolve document upload progress bar issue
docs(api): update endpoint documentation
test(backend): add unit tests for query engine
```

### Pull Request Process

1. **Create Feature Branch**
   ```bash
   git checkout -b feature/your-feature-name
   ```

2. **Make Changes**
   - Write clean, well-documented code
   - Add tests for new functionality
   - Update documentation if needed

3. **Test Your Changes**
   ```bash
   # Backend tests
   cd backend
   pytest
   
   # Frontend tests
   cd frontend
   npm test
   
   # Integration tests
   docker-compose -f docker-compose.test.yml up --abort-on-container-exit
   ```

4. **Commit and Push**
   ```bash
   git add .
   git commit -m "feat(scope): your commit message"
   git push origin feature/your-feature-name
   ```

5. **Create Pull Request**
   - Use the PR template
   - Link related issues
   - Request reviews from maintainers

## 🧪 Testing

### Backend Testing

```bash
cd backend

# Run all tests
pytest

# Run with coverage
pytest --cov=backend --cov-report=html

# Run specific test file
pytest tests/test_query_engine.py

# Run with verbose output
pytest -v
```

### Frontend Testing

```bash
cd frontend

# Run all tests
npm test

# Run with coverage
npm run test:coverage

# Run specific test
npm test -- --testNamePattern="DocumentUploader"
```

### Integration Testing

```bash
# Start test environment
docker-compose -f docker-compose.test.yml up --build

# Run integration tests
docker-compose -f docker-compose.test.yml exec backend pytest tests/integration/
```

### Test Guidelines

- Write unit tests for all new functions
- Include integration tests for API endpoints
- Test error cases and edge conditions
- Aim for >80% code coverage
- Use descriptive test names

```python
# Good test example
def test_query_engine_classifies_sql_query():
    """Test that SQL queries are correctly classified."""
    query_engine = QueryEngine()
    query = "How many employees are in the IT department?"
    
    query_type = query_engine.classify_query(query)
    
    assert query_type == "sql"
```

## 📚 Documentation

### Code Documentation

- Add docstrings to all public functions and classes
- Include type hints
- Provide examples for complex functions
- Update README.md for user-facing changes

```python
def process_query(self, query: str, query_type: Optional[str] = None) -> Dict[str, Any]:
    """
    Process a natural language query and return results.
    
    Args:
        query: Natural language query string
        query_type: Optional query type hint ('sql', 'document', 'hybrid')
        
    Returns:
        Dictionary containing query results and metadata
        
    Raises:
        QueryProcessingError: If query processing fails
        
    Example:
        >>> engine = QueryEngine()
        >>> result = engine.process_query("How many employees are there?")
        >>> print(result['results'])
    """
```

### API Documentation

- Update OpenAPI/Swagger documentation
- Include request/response examples
- Document error codes and messages
- Add parameter descriptions

### User Documentation

- Update README.md for new features
- Add screenshots for UI changes
- Update setup instructions if needed
- Create migration guides for breaking changes

## 🐛 Bug Reports

When reporting bugs, please include:

1. **Environment Information**
   - OS and version
   - Python version
   - Node.js version
   - Docker version

2. **Steps to Reproduce**
   - Clear, numbered steps
   - Expected vs actual behavior
   - Screenshots if applicable

3. **Logs and Error Messages**
   - Full error traceback
   - Application logs
   - Browser console errors (for frontend issues)

4. **Additional Context**
   - Database type and version
   - Sample data if relevant
   - Workarounds you've tried

## 💡 Feature Requests

When requesting features:

1. **Use Case**
   - Describe the problem you're trying to solve
   - Explain why existing features don't work
   - Provide real-world examples

2. **Proposed Solution**
   - Describe your ideal solution
   - Consider alternative approaches
   - Think about implementation complexity

3. **Additional Context**
   - Related issues or discussions
   - Similar features in other tools
   - Potential impact on existing functionality

## 🏗️ Architecture Guidelines

### Backend Architecture

- Follow the existing pattern of models, schemas, and main app
- Keep business logic in model classes
- Use dependency injection for external services
- Implement proper error handling and logging

### Frontend Architecture

- Use functional components with hooks
- Keep components small and focused
- Use context for global state
- Implement proper loading and error states

### Database Changes

- Create migration scripts for schema changes
- Include both up and down migrations
- Test migrations on sample data
- Document breaking changes

## 🔒 Security

### Security Guidelines

- Never commit secrets or API keys
- Use environment variables for sensitive data
- Validate all user inputs
- Implement proper authentication for production
- Use HTTPS in production environments

### Security Checklist

- [ ] No hardcoded passwords or API keys
- [ ] Input validation on all endpoints
- [ ] SQL injection prevention
- [ ] XSS protection
- [ ] CSRF protection
- [ ] Rate limiting implemented
- [ ] Error messages don't leak sensitive info

## 📊 Performance

### Performance Guidelines

- Profile code before optimizing
- Use async/await for I/O operations
- Implement caching where appropriate
- Monitor memory usage
- Test with realistic data volumes

### Performance Checklist

- [ ] Database queries are optimized
- [ ] Proper indexing implemented
- [ ] Caching strategy in place
- [ ] Async operations used where possible
- [ ] Memory leaks prevented
- [ ] Response times meet requirements

## 🎯 Release Process

### Versioning

We use [Semantic Versioning](https://semver.org/):
- **MAJOR**: Breaking changes
- **MINOR**: New features (backward compatible)
- **PATCH**: Bug fixes (backward compatible)

### Release Checklist

- [ ] All tests passing
- [ ] Documentation updated
- [ ] CHANGELOG.md updated
- [ ] Version bumped
- [ ] Release notes written
- [ ] Docker images tagged
- [ ] Deployment tested

## 📞 Getting Help

- **GitHub Issues**: For bugs and feature requests
- **GitHub Discussions**: For questions and general discussion
- **Code Review**: Ask maintainers for feedback
- **Documentation**: Check existing docs and examples

## 🙏 Recognition

Contributors will be:
- Listed in the project README
- Mentioned in release notes
- Invited to the maintainer team for significant contributions

Thank you for contributing to the NLP Query Engine! 🚀
