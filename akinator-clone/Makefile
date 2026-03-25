.PHONY: help setup dev dev-api dev-web build test db-migrate db-seed ingest-wikidata clean

help:
	@echo "Akinator Clone - Development Commands"
	@echo "======================================"
	@echo "make setup          - Install dependencies"
	@echo "make dev            - Start all services with Docker"
	@echo "make dev-api        - Start API only (requires DB running)"
	@echo "make dev-web        - Start frontend only"
	@echo "make build          - Build all services"
	@echo "make test           - Run backend tests"
	@echo "make db-migrate     - Run database migrations"
	@echo "make db-seed        - Seed database with sample data"
	@echo "make ingest-wiki    - Ingest Wikidata"
	@echo "make clean          - Clean up containers and volumes"

setup:
	cd apps/web && npm install
	cd apps/api && pip install -r requirements.txt

dev:
	docker-compose up

dev-api:
	cd apps/api && python -m uvicorn app.main:app --reload --host 0.0.0.0 --port 8000

dev-web:
	cd apps/web && npm run dev

build:
	docker-compose build

test:
	cd apps/api && pytest

db-migrate:
	cd apps/api && alembic upgrade head

db-seed:
	cd apps/api && python -m app.jobs.seed_data

ingest-wiki:
	cd apps/api && python -m app.jobs.wikidata_ingestion

clean:
	docker-compose down -v
