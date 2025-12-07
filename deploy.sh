#!/bin/bash

# SENTRIX Backend Deployment Script
# Initializes and starts the backend API

set -e  # Exit on error

echo "=================================================="
echo "  SENTRIX Backend Deployment Script"
echo "=================================================="

# Color codes
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

# Directories
PROJECT_ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
VENV_DIR="$PROJECT_ROOT/venv"

# Functions
print_step() {
    echo -e "${GREEN}[STEP]${NC} $1"
}

print_error() {
    echo -e "${RED}[ERROR]${NC} $1"
}

print_warning() {
    echo -e "${YELLOW}[WARNING]${NC} $1"
}

print_success() {
    echo -e "${GREEN}[SUCCESS]${NC} $1"
}

# Check Python
print_step "Checking Python installation..."
if ! command -v python3 &> /dev/null; then
    print_error "Python 3 is not installed"
    exit 1
fi
PYTHON_VERSION=$(python3 --version)
print_success "Found $PYTHON_VERSION"

# Create venv if not exists
if [ ! -d "$VENV_DIR" ]; then
    print_step "Creating virtual environment..."
    python3 -m venv "$VENV_DIR"
    print_success "Virtual environment created"
else
    print_warning "Virtual environment already exists"
fi

# Activate venv
print_step "Activating virtual environment..."
source "$VENV_DIR/bin/activate"
print_success "Virtual environment activated"

# Upgrade pip
print_step "Upgrading pip..."
pip install --upgrade pip setuptools wheel > /dev/null
print_success "pip upgraded"

# Install dependencies
print_step "Installing dependencies..."
if [ -f "$PROJECT_ROOT/requirements.txt" ]; then
    pip install -r "$PROJECT_ROOT/requirements.txt"
    print_success "Dependencies installed"
else
    print_error "requirements.txt not found"
    exit 1
fi

# Check .env file
print_step "Checking environment configuration..."
if [ ! -f "$PROJECT_ROOT/.env" ]; then
    if [ -f "$PROJECT_ROOT/.env.example" ]; then
        print_warning ".env not found, creating from .env.example..."
        cp "$PROJECT_ROOT/.env.example" "$PROJECT_ROOT/.env"
        print_warning "Please edit .env with your configuration"
    else
        print_error ".env.example not found"
        exit 1
    fi
else
    print_success ".env file exists"
fi

# Check Docker containers (optional)
print_step "Checking Docker containers..."
if command -v docker-compose &> /dev/null; then
    if docker-compose -f "$PROJECT_ROOT/docker-compose.yml" ps 2>/dev/null | grep -q "sentrix-db"; then
        print_success "PostgreSQL container is running"
    else
        print_warning "PostgreSQL container is not running"
        read -p "Do you want to start Docker containers? (y/n) " -n 1 -r
        echo
        if [[ $REPLY =~ ^[Yy]$ ]]; then
            docker-compose -f "$PROJECT_ROOT/docker-compose.yml" up -d
            print_success "Docker containers started"
            sleep 5
        fi
    fi
else
    print_warning "Docker is not installed, skipping container check"
fi

# Initialize database
print_step "Initializing database..."
cd "$PROJECT_ROOT"
python -c "from backend.database.database import init_db; init_db()" 2>/dev/null
print_success "Database initialized"

# Create data directories
print_step "Creating data directories..."
mkdir -p "$PROJECT_ROOT/data/rdf"
mkdir -p "$PROJECT_ROOT/logs"
mkdir -p "$PROJECT_ROOT/models_cache"
print_success "Data directories created"

# Summary
echo ""
echo "=================================================="
print_success "Deployment Complete!"
echo "=================================================="
echo ""
echo "Next steps:"
echo "1. Edit .env file with your configuration"
echo "2. Start the API server:"
echo "   source venv/bin/activate"
echo "   python -m uvicorn backend.main:app --reload --host 0.0.0.0 --port 8000"
echo ""
echo "3. Access the API at:"
echo "   - Main: http://localhost:8000"
echo "   - Docs: http://localhost:8000/docs"
echo "   - ReDoc: http://localhost:8000/redoc"
echo ""
echo "4. Run tests:"
echo "   python test_api.py"
echo ""
