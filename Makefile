.PHONY: help install setup setup-full check-env create-venv start-docker generate-cvs process-cvs start-backend start-frontend run-all stop clean test test-unit test-coverage

help:
	@echo "AI-Powered CV Screener - Available Commands"
	@echo "==========================================="
	@echo "make setup-full       - Complete automated setup (recommended for first time)"
	@echo "make install          - Install Python dependencies"
	@echo "make setup            - Quick setup (install + start docker)"
	@echo "make create-venv      - Create Python virtual environment"
	@echo "make check-env        - Check prerequisites (Python, Docker, API key)"
	@echo "make start-docker     - Start ChromaDB in Docker"
	@echo "make generate-cvs     - Generate 30 CVs using OpenAI"
	@echo "make process-cvs      - Process CVs and create vector store"
	@echo "make start-backend    - Start FastAPI backend server"
	@echo "make start-frontend   - Start frontend (open in browser)"
	@echo "make run-all          - Run complete pipeline"
	@echo "make test             - Run all tests"
	@echo "make test-unit        - Run unit tests only"
	@echo "make test-coverage    - Run tests with coverage report"
	@echo "make stop             - Stop Docker containers"
	@echo "make clean            - Clean generated files"

# Check prerequisites
check-env:
	@echo "Checking prerequisites..."
	@command -v python3 >/dev/null 2>&1 || { echo "Python 3 is required but not installed. Aborting."; exit 1; }
	@echo "✓ Python 3 found: $$(python3 --version)"
	@command -v docker >/dev/null 2>&1 || { echo "Docker is required but not installed. Aborting."; exit 1; }
	@echo "✓ Docker found: $$(docker --version)"
	@command -v docker-compose >/dev/null 2>&1 || { echo "Docker Compose is required but not installed. Aborting."; exit 1; }
	@echo "✓ Docker Compose found: $$(docker-compose --version)"
	@if [ ! -f .env ]; then \
		echo ".env file not found"; \
		if [ -f .env.example ]; then \
			echo "Creating .env from .env.example..."; \
			cp .env.example .env; \
			echo "✓ Created .env file"; \
			echo ""; \
			echo " IMPORTANT: Please edit .env and add your OPENAI_API_KEY"; \
			echo "   Get your API key from: https://platform.openai.com/api-keys"; \
			exit 1; \
		else \
			echo ".env.example not found. Please create .env manually."; \
			exit 1; \
		fi \
	fi
	@if grep -q "your_openai_api_key_here" .env 2>/dev/null || ! grep -q "OPENAI_API_KEY=" .env 2>/dev/null; then \
		echo "OPENAI_API_KEY not configured in .env"; \
		echo "   Please edit .env and add your OpenAI API key"; \
		exit 1; \
	fi
	@echo "✓ OPENAI_API_KEY is configured"
	@echo "✓ All prerequisites met!"

# Create virtual environment
create-venv:
	@echo "Creating Python virtual environment..."
	@if [ ! -d ".venv" ]; then \
		python3 -m venv .venv; \
		echo "✓ Virtual environment created at .venv/"; \
		echo ""; \
		echo "To activate it manually, run:"; \
		echo "  source .venv/bin/activate"; \
	else \
		echo "✓ Virtual environment already exists"; \
	fi

# Install dependencies (assumes venv is activated or uses system Python)
install:
	@echo "Installing dependencies..."
	@pip install --upgrade pip
	@pip install -r requirements.txt
	@echo "✓ Dependencies installed"

# Complete automated setup (equivalent to setup.sh)
setup-full: check-env create-venv
	@echo ""
	@echo "=========================================="
	@echo "Running complete setup..."
	@echo "=========================================="
	@echo ""
	@echo "Installing dependencies..."
	@bash -c "source .venv/bin/activate && pip install --upgrade pip && pip install -r requirements.txt"
	@echo ""
	@echo "Creating data directories..."
	@mkdir -p data/generated_cvs data/chroma_db
	@echo "✓ Data directories created"
	@echo ""
	@echo "Starting ChromaDB in Docker..."
	@docker-compose up -d
	@echo "Waiting for ChromaDB to be ready..."
	@sleep 5
	@if curl -s http://localhost:8000/api/v1/heartbeat > /dev/null 2>&1; then \
		echo "✓ ChromaDB is running"; \
	else \
		echo "ChromaDB may not be ready yet. Check with: docker-compose logs"; \
	fi
	@echo ""
	@echo "=========================================="
	@echo "Setup Complete!"
	@echo "=========================================="
	@echo ""
	@echo "Next steps:"
	@echo "1. Generate CVs:        make generate-cvs"
	@echo "2. Process CVs:         make process-cvs"
	@echo "3. Start backend:       make start-backend"
	@echo "4. Open frontend:       make start-frontend"
	@echo ""
	@echo "Or run everything:      make run-all"
	@echo ""
	@echo "To activate the virtual environment:"
	@echo "  source .venv/bin/activate"
	@echo ""

# Quick setup (backward compatible)
setup: install start-docker
	@echo "✓ Quick setup complete!"
	@echo ""
	@echo "Note: For first-time setup, use 'make setup-full' instead"

test:
	@echo "Running all tests..."
	@bash -c "source .venv/bin/activate && pytest tests/ -v"

test-unit:
	@echo "Running unit tests (excluding integration)..."
	@bash -c "source .venv/bin/activate && pytest tests/ -v -m 'not integration'"


test-coverage:
	@echo "Running tests with coverage report..."
	@bash -c "source .venv/bin/activate && pytest tests/ --cov=src --cov-report=html --cov-report=term -v"
	@echo "Coverage report generated in htmlcov/index.html"

start-docker:
	@echo "Starting ChromaDB in Docker..."
	docker-compose up -d
	@echo "Waiting for ChromaDB to be ready..."
	@sleep 5
	@echo "ChromaDB is running on http://localhost:8000"

generate-cvs:
	@echo "Generating CVs using OpenAI..."
	.venv/bin/python -m src.data_generation.generate_cvs

process-cvs:
	@echo "Processing CVs and creating vector store..."
	.venv/bin/python -m src.ingestion.rag_pipeline

start-backend:
	@echo "Starting FastAPI backend..."
	.venv/bin/python -m src.api.main

start-frontend:
	@echo "Opening frontend in browser..."
	@echo "Frontend available at: file://$(PWD)/src/frontend/index.html"
	@xdg-open src/frontend/index.html 2>/dev/null || open src/frontend/index.html 2>/dev/null || echo "Please open src/frontend/index.html in your browser"

run-all: start-docker generate-cvs process-cvs
	@echo "Pipeline complete! Now start the backend with: make start-backend"

stop:
	@echo "Stopping Docker containers..."
	docker-compose down

clean:
	@echo "Cleaning generated files..."
	rm -rf data/generated_cvs/*
	rm -rf data/chroma_db/*
	find . -type d -name "__pycache__" -exec rm -rf {} + 2>/dev/null || true
	find . -type f -name "*.pyc" -delete 2>/dev/null || true
	@echo "Clean complete!"
