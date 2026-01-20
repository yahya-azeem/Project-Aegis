# Project Aegis Makefile
# Simplified commands for common tasks

.PHONY: help deploy stop restart logs shell backup update test clean

# Default target
help:
	@echo "Project Aegis - Autonomous AI Red Team Pentester"
	@echo ""
	@echo "Available commands:"
	@echo "  deploy     - Deploy the full infrastructure"
	@echo "  stop       - Stop all services"
	@echo "  restart    - Restart all services"
	@echo "  logs       - View logs (use: make logs SERVICE=n8n)"
	@echo "  shell      - Get shell access (use: make shell SERVICE=n8n)"
	@echo "  backup     - Create backup of databases"
	@echo "  update     - Update to latest Docker images"
	@echo "  test       - Run integration tests"
	@echo "  clean      - Clean up all data and containers"
	@echo "  status     - Show service status"
	@echo ""
	@echo "Environment variables:"
	@echo "  SERVICE     - Service name for logs/shell commands"

# Deploy the full stack
deploy:
	@echo "Deploying Project Aegis..."
	./deploy.sh deploy

# Stop all services
stop:
	@echo "Stopping Project Aegis..."
	docker-compose down

# Restart all services
restart:
	@echo "Restarting Project Aegis..."
	docker-compose restart

# View logs
logs:
	@if [ -z "$(SERVICE)" ]; then \
		docker-compose logs -f; \
	else \
		docker-compose logs -f $(SERVICE); \
	fi

# Get shell access
shell:
	@if [ -z "$(SERVICE)" ]; then \
		echo "Usage: make shell SERVICE=[service-name]"; \
		echo "Available services: n8n, neo4j, redis, kali-mcp"; \
	else \
		docker-compose exec $(SERVICE) /bin/bash; \
	fi

# Create backup
backup:
	@echo "Creating backup..."
	./deploy.sh backup

# Update to latest images
update:
	@echo "Updating Project Aegis..."
	./deploy.sh update

# Run tests
test:
	@echo "Running integration tests..."
	@if [ -d "tests" ]; then \
		python3 -m pytest tests/ -v; \
	else \
		echo "No tests directory found"; \
	fi

# Clean up everything
clean:
	@echo "Cleaning up Project Aegis..."
	docker-compose down -v
	docker-compose rm -f
	docker system prune -f
	rm -rf data/
	rm -rf logs/
	rm -rf reports/

# Show status
status:
	@echo "Project Aegis Service Status:"
	@docker-compose ps
	@echo ""
	@echo "Service URLs:"
	@echo "  n8n:        http://localhost:5678"
	@echo "  Neo4j:      http://localhost:7474"
	@echo "  Qdrant:     http://localhost:6333/dashboard"
	@echo "  MCP Server: http://localhost:8080"

# Quick development setup
dev-setup:
	@echo "Setting up development environment..."
	@pip3 install -r requirements.txt 2>/dev/null || echo "No requirements.txt found"
	@chmod +x deploy.sh
	@chmod +x scripts/*.py 2>/dev/null || true
	@echo "Development environment ready"

# Populate databases
populate-db:
	@echo "Populating databases..."
	docker-compose exec kali-mcp python3 /app/mcp-server/populate-qdrant.py

# Generate documentation
docs:
	@echo "Generating documentation..."
	@if command -v sphinx &> /dev/null; then \
		sphinx-build -M html docs/ docs/_build; \
	else \
		echo "Sphinx not installed, skipping documentation generation"; \
	fi

# Security scan on the codebase
security-scan:
	@echo "Running security scan..."
	@if command -v bandit &> /dev/null; then \
		bandit -r . -f json -o security-scan.json || true; \
		echo "Security scan results saved to security-scan.json"; \
	else \
		echo "Bandit not installed, install with: pip3 install bandit"; \
	fi

# Lint code
lint:
	@echo "Running code linting..."
	@if command -v flake8 &> /dev/null; then \
		flake8 . --count --select=E9,F63,F7,F82 --show-source --statistics; \
	else \
		echo "Flake8 not installed, install with: pip3 install flake8"; \
	fi

# Format code
format:
	@echo "Formatting code..."
	@if command -v black &> /dev/null; then \
		black . --line-length 88; \
	else \
		echo "Black not installed, install with: pip3 install black"; \
	fi

# Show environment variables
env:
	@echo "Environment configuration:"
	@if [ -f .env ]; then \
		grep -v "^#" .env | grep -v "^$$" | sort; \
	else \
		echo "No .env file found. Copy from .env.template"; \
	fi