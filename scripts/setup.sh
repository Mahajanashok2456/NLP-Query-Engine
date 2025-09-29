#!/bin/bash

# NLP Query Engine Setup Script
# This script sets up the development environment for the NLP Query Engine

set -e

echo "🚀 Setting up NLP Query Engine for Employee Data..."

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

# Function to print colored output
print_status() {
    echo -e "${BLUE}[INFO]${NC} $1"
}

print_success() {
    echo -e "${GREEN}[SUCCESS]${NC} $1"
}

print_warning() {
    echo -e "${YELLOW}[WARNING]${NC} $1"
}

print_error() {
    echo -e "${RED}[ERROR]${NC} $1"
}

# Check if Docker is installed
check_docker() {
    print_status "Checking Docker installation..."
    if ! command -v docker &> /dev/null; then
        print_error "Docker is not installed. Please install Docker first."
        exit 1
    fi
    
    if ! command -v docker-compose &> /dev/null; then
        print_error "Docker Compose is not installed. Please install Docker Compose first."
        exit 1
    fi
    
    print_success "Docker and Docker Compose are installed"
}

# Check if Python is installed
check_python() {
    print_status "Checking Python installation..."
    if ! command -v python3 &> /dev/null; then
        print_error "Python 3 is not installed. Please install Python 3.8+ first."
        exit 1
    fi
    
    # Check Python version
    PYTHON_VERSION=$(python3 -c 'import sys; print(".".join(map(str, sys.version_info[:2])))')
    if [[ $(echo "$PYTHON_VERSION 3.8" | awk '{print ($1 < $2)}') == 1 ]]; then
        print_error "Python 3.8+ is required. Current version: $PYTHON_VERSION"
        exit 1
    fi
    
    print_success "Python $PYTHON_VERSION is installed"
}

# Check if Node.js is installed
check_node() {
    print_status "Checking Node.js installation..."
    if ! command -v node &> /dev/null; then
        print_error "Node.js is not installed. Please install Node.js 16+ first."
        exit 1
    fi
    
    # Check Node version
    NODE_VERSION=$(node -v | cut -d'v' -f2)
    if [[ $(echo "$NODE_VERSION 16.0.0" | awk '{print ($1 < $2)}') == 1 ]]; then
        print_error "Node.js 16+ is required. Current version: $NODE_VERSION"
        exit 1
    fi
    
    print_success "Node.js $NODE_VERSION is installed"
}

# Create necessary directories
create_directories() {
    print_status "Creating necessary directories..."
    mkdir -p data temp logs backups
    mkdir -p backend/models
    mkdir -p frontend/src/components
    mkdir -p database
    mkdir -p nginx/ssl
    print_success "Directories created"
}

# Setup environment file
setup_environment() {
    print_status "Setting up environment configuration..."
    if [ ! -f .env ]; then
        cp env.example .env
        print_success "Environment file created from template"
        print_warning "Please review and update .env file with your configuration"
    else
        print_warning ".env file already exists, skipping..."
    fi
}

# Install Python dependencies
install_python_deps() {
    print_status "Installing Python dependencies..."
    if [ -f requirements.txt ]; then
        python3 -m pip install --upgrade pip
        python3 -m pip install -r requirements.txt
        print_success "Python dependencies installed"
    else
        print_error "requirements.txt not found"
        exit 1
    fi
}

# Install Node.js dependencies
install_node_deps() {
    print_status "Installing Node.js dependencies..."
    if [ -d frontend ]; then
        cd frontend
        if [ -f package.json ]; then
            npm install
            print_success "Node.js dependencies installed"
        else
            print_error "package.json not found in frontend directory"
            exit 1
        fi
        cd ..
    else
        print_error "Frontend directory not found"
        exit 1
    fi
}

# Setup database
setup_database() {
    print_status "Setting up database..."
    
    # Check if PostgreSQL is running
    if ! pg_isready -h localhost -p 5432 &> /dev/null; then
        print_warning "PostgreSQL is not running. Starting with Docker..."
        
        # Start only the database service
        docker-compose up -d postgres
        
        # Wait for database to be ready
        print_status "Waiting for database to be ready..."
        sleep 10
        
        # Check again
        if ! pg_isready -h localhost -p 5432 &> /dev/null; then
            print_error "Failed to start PostgreSQL. Please check Docker setup."
            exit 1
        fi
    fi
    
    print_success "Database is ready"
}

# Initialize database with sample data
init_database() {
    print_status "Initializing database with sample data..."
    
    if [ -f database/init.sql ]; then
        # Use docker-compose to run the initialization
        docker-compose exec -T postgres psql -U postgres -d employee_db < database/init.sql
        print_success "Database initialized with sample data"
    else
        print_warning "init.sql not found, skipping database initialization"
    fi
}

# Build Docker images
build_docker_images() {
    print_status "Building Docker images..."
    docker-compose build
    print_success "Docker images built"
}

# Start services
start_services() {
    print_status "Starting services..."
    
    # Start all services
    docker-compose up -d
    
    # Wait for services to be ready
    print_status "Waiting for services to be ready..."
    sleep 15
    
    # Check if services are running
    if docker-compose ps | grep -q "Up"; then
        print_success "Services started successfully"
    else
        print_error "Failed to start some services. Check logs with: docker-compose logs"
        exit 1
    fi
}

# Run tests
run_tests() {
    print_status "Running basic tests..."
    
    # Test backend health
    if curl -f http://localhost:8000/api/health &> /dev/null; then
        print_success "Backend API is responding"
    else
        print_warning "Backend API is not responding"
    fi
    
    # Test frontend
    if curl -f http://localhost:3000 &> /dev/null; then
        print_success "Frontend is accessible"
    else
        print_warning "Frontend is not accessible"
    fi
    
    print_success "Basic tests completed"
}

# Display setup information
display_info() {
    echo ""
    echo "🎉 Setup completed successfully!"
    echo ""
    echo "📋 Access Information:"
    echo "  • Frontend: http://localhost:3000"
    echo "  • Backend API: http://localhost:8000"
    echo "  • API Documentation: http://localhost:8000/docs"
    echo "  • Database: localhost:5432 (postgres/postgres123)"
    echo ""
    echo "🔧 Useful Commands:"
    echo "  • Start services: docker-compose up -d"
    echo "  • Stop services: docker-compose down"
    echo "  • View logs: docker-compose logs -f"
    echo "  • Restart services: docker-compose restart"
    echo ""
    echo "📚 Next Steps:"
    echo "  1. Open http://localhost:3000 in your browser"
    echo "  2. Connect to the sample database"
    echo "  3. Upload some documents for testing"
    echo "  4. Try some natural language queries"
    echo ""
    echo "💡 Example Queries:"
    echo "  • 'How many employees are in the IT department?'"
    echo "  • 'Show me all employees with salary above 80000'"
    echo "  • 'What projects is John Doe working on?'"
    echo ""
}

# Main setup function
main() {
    echo "Starting NLP Query Engine setup..."
    echo ""
    
    # Run setup steps
    check_docker
    check_python
    check_node
    create_directories
    setup_environment
    install_python_deps
    install_node_deps
    setup_database
    build_docker_images
    start_services
    init_database
    run_tests
    display_info
}

# Handle script arguments
case "${1:-}" in
    --help|-h)
        echo "NLP Query Engine Setup Script"
        echo ""
        echo "Usage: $0 [OPTIONS]"
        echo ""
        echo "Options:"
        echo "  --help, -h     Show this help message"
        echo "  --docker-only  Only setup Docker services"
        echo "  --dev-only     Only setup development environment (no Docker)"
        echo ""
        exit 0
        ;;
    --docker-only)
        print_status "Setting up Docker services only..."
        check_docker
        create_directories
        setup_environment
        build_docker_images
        start_services
        init_database
        display_info
        ;;
    --dev-only)
        print_status "Setting up development environment only..."
        check_python
        check_node
        create_directories
        setup_environment
        install_python_deps
        install_node_deps
        print_success "Development environment ready"
        print_warning "You'll need to start the database and services separately"
        ;;
    *)
        main
        ;;
esac
