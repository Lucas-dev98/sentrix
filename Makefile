.PHONY: help install venv dev prod test lint format clean docker-build docker-up docker-down db-init api docs

help:
	@echo "SENTRIX Backend - Available Commands"
	@echo "===================================="
	@echo "Development:"
	@echo "  make venv          - Create virtual environment"
	@echo "  make install       - Install dependencies"
	@echo "  make dev           - Run development server"
	@echo "  make test          - Run tests"
	@echo "  make lint          - Run linters"
	@echo "  make format        - Format code with black"
	@echo ""
	@echo "Database:"
	@echo "  make db-init       - Initialize database"
	@echo "  make docker-up     - Start Docker containers"
	@echo "  make docker-down   - Stop Docker containers"
	@echo ""
	@echo "Production:"
	@echo "  make prod          - Run production server"
	@echo "  make docker-build  - Build Docker image"
	@echo ""
	@echo "Utilities:"
	@echo "  make clean         - Clean cache and logs"
	@echo "  make docs          - Open API docs"

venv:
	python3 -m venv venv
	source venv/bin/activate && pip install --upgrade pip setuptools wheel

install:
	source venv/bin/activate && pip install -r requirements.txt

install-dev:
	source venv/bin/activate && pip install -r requirements-dev.txt

dev:
	source venv/bin/activate && python -m uvicorn backend.main:app --reload --host 0.0.0.0 --port 8000

prod:
	source venv/bin/activate && python -m uvicorn backend.main:app --host 0.0.0.0 --port 8000

test:
	source venv/bin/activate && python test_api.py

lint:
	source venv/bin/activate && flake8 backend/ src/ --max-line-length=100 && mypy backend/ --ignore-missing-imports

format:
	source venv/bin/activate && black backend/ src/ test_api.py && isort backend/ src/

clean:
	find . -type d -name __pycache__ -exec rm -rf {} + 2>/dev/null || true
	find . -type f -name "*.pyc" -delete
	find . -type d -name .pytest_cache -exec rm -rf {} + 2>/dev/null || true
	find . -type d -name .mypy_cache -exec rm -rf {} + 2>/dev/null || true
	rm -rf dist/ build/ *.egg-info
	rm -rf logs/*

db-init:
	source venv/bin/activate && python -c "from backend.database.database import init_db; init_db()"

docker-build:
	docker-compose build --no-cache

docker-up:
	docker-compose up -d

docker-down:
	docker-compose down

docker-logs:
	docker-compose logs -f backend

docker-ps:
	docker-compose ps

docs:
	@echo "Opening API documentation at http://localhost:8000/docs"
	@python -m webbrowser "http://localhost:8000/docs" 2>/dev/null || echo "Please open http://localhost:8000/docs manually"

.DEFAULT_GOAL := help
