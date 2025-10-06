# NFT Auction Platform Makefile

.PHONY: help install build start stop restart logs clean test lint format

# Default target
help: ## Show this help message
	@echo "NFT Auction Platform - Available Commands:"
	@echo ""
	@grep -E '^[a-zA-Z_-]+:.*?## .*$$' $(MAKEFILE_LIST) | sort | awk 'BEGIN {FS = ":.*?## "}; {printf "\033[36m%-20s\033[0m %s\n", $$1, $$2}'

# Installation
install: ## Install all dependencies
	@echo "Installing backend dependencies..."
	cd backend && pip install -r requirements.txt
	@echo "Installing frontend dependencies..."
	cd frontend && npm install

install-dev: ## Install development dependencies
	@echo "Installing development dependencies..."
	cd backend && pip install -r requirements.txt
	cd frontend && npm install

# Building
build: ## Build all services
	@echo "Building backend..."
	cd backend && python -m build
	@echo "Building frontend..."
	cd frontend && npm run build

build-docker: ## Build Docker images
	@echo "Building Docker images..."
	docker-compose build

# Development
dev: ## Start development environment
	@echo "Starting development environment..."
	docker-compose -f docker-compose.yml -f docker-compose.dev.yml up -d

start: ## Start production environment
	@echo "Starting production environment..."
	docker-compose up -d

stop: ## Stop all services
	@echo "Stopping all services..."
	docker-compose down

restart: ## Restart all services
	@echo "Restarting all services..."
	docker-compose restart

# Database
db-migrate: ## Run database migrations
	@echo "Running database migrations..."
	cd backend && python -m alembic upgrade head

db-reset: ## Reset database
	@echo "Resetting database..."
	docker-compose down -v
	docker-compose up -d postgres
	sleep 10
	$(MAKE) db-migrate

db-shell: ## Open database shell
	@echo "Opening database shell..."
	docker-compose exec postgres psql -U postgres -d nft_auction_db

# Testing
test: ## Run all tests
	@echo "Running backend tests..."
	cd backend && python -m pytest tests/ -v
	@echo "Running frontend tests..."
	cd frontend && npm test

test-backend: ## Run backend tests only
	@echo "Running backend tests..."
	cd backend && python -m pytest tests/ -v

test-frontend: ## Run frontend tests only
	@echo "Running frontend tests..."
	cd frontend && npm test

test-coverage: ## Run tests with coverage
	@echo "Running tests with coverage..."
	cd backend && python -m pytest tests/ --cov=. --cov-report=html
	cd frontend && npm run test:coverage

# Code Quality
lint: ## Run linting
	@echo "Linting backend..."
	cd backend && python -m flake8 . && python -m mypy .
	@echo "Linting frontend..."
	cd frontend && npm run lint

format: ## Format code
	@echo "Formatting backend..."
	cd backend && python -m black . && python -m isort .
	@echo "Formatting frontend..."
	cd frontend && npm run format

# Logs
logs: ## Show logs for all services
	docker-compose logs -f

logs-backend: ## Show backend logs
	docker-compose logs -f backend

logs-frontend: ## Show frontend logs
	docker-compose logs -f frontend

logs-db: ## Show database logs
	docker-compose logs -f postgres

# Maintenance
clean: ## Clean up containers and volumes
	@echo "Cleaning up..."
	docker-compose down -v
	docker system prune -f
	cd frontend && rm -rf .next node_modules
	cd backend && find . -type d -name __pycache__ -exec rm -rf {} +

clean-docker: ## Clean up Docker images
	@echo "Cleaning up Docker images..."
	docker-compose down --rmi all -v
	docker system prune -af

# Security
security-check: ## Run security checks
	@echo "Running security checks..."
	cd backend && python -m safety check
	cd frontend && npm audit

# Monitoring
monitor: ## Show system monitoring
	@echo "System Status:"
	docker-compose ps
	@echo ""
	@echo "Resource Usage:"
	docker stats --no-stream

# Backup
backup-db: ## Backup database
	@echo "Backing up database..."
	docker-compose exec postgres pg_dump -U postgres nft_auction_db > backup_$(shell date +%Y%m%d_%H%M%S).sql

# Production
deploy: ## Deploy to production
	@echo "Deploying to production..."
	$(MAKE) build-docker
	$(MAKE) start
	$(MAKE) db-migrate

# Quick setup for new developers
setup: ## Quick setup for new developers
	@echo "Setting up NFT Auction Platform..."
	cp env.example .env
	$(MAKE) install
	$(MAKE) build-docker
	$(MAKE) start
	sleep 30
	$(MAKE) db-migrate
	@echo "Setup complete! Visit http://localhost:3000"

# Health check
health: ## Check system health
	@echo "Checking system health..."
	@curl -f http://localhost:8000/health || echo "Backend not responding"
	@curl -f http://localhost:3000 || echo "Frontend not responding"
	@docker-compose exec postgres pg_isready -U postgres || echo "Database not responding"

# Documentation
docs: ## Generate documentation
	@echo "Generating documentation..."
	cd backend && python -m pydoc -w .
	@echo "Documentation generated in backend/"

# Environment specific
env-dev: ## Set development environment
	@echo "Setting development environment..."
	cp env.example .env
	sed -i 's/DEBUG=False/DEBUG=True/g' .env

env-prod: ## Set production environment
	@echo "Setting production environment..."
	cp env.example .env
	sed -i 's/DEBUG=True/DEBUG=False/g' .env
	sed -i 's/SECRET_KEY=your-super-secret-key-here-change-this-in-production/SECRET_KEY=$(shell openssl rand -hex 32)/g' .env
