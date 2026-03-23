.PHONY: help install test lint run clean docker-build

# Show help
help:
	@echo "Available commands:"
	@echo "  install      - Install project and dependencies"
	@echo "  test         - Run all unit and integration tests"
	@echo "  lint         - Check code style with ruff"
	@echo "  run          - Quick test run (8.8.8.8)"
	@echo "  serve        - Start the FastAPI REST server"
	@echo "  export-html  - Generate an HTML report of recent lookups"
	@echo "  docker-build - Build the Docker image"
	@echo "  clean        - Remove temporary data and cache files"

# Install locally
install:
	pip install .

# Run tests
test:
	pytest

# Style checks
lint:
	ruff check .

# Remove artifacts
clean:
	rm -rf data/
	find . -type d -name "__pycache__" -exec rm -rf {} +
	find . -type f -name "*.pyc" -delete

# Quick smoke test
run:
	python -m app.cli enrich 8.8.8.8

# Start the REST API
serve:
	python -m app.cli serve

# Generate HTML report
export-html:
	python -m app.cli export --input all --output report.html --format html

# Deploy in-house via Docker
deploy:
	./deploy.sh

# Containerize
docker-build:
	docker build -t ioc-bot .
