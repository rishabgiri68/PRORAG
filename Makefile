.PHONY: help test lint build up down logs k8s-apply k8s-delete

help:
	@echo "ProRAG DevOps Commands:"
	@echo "  make test       - Run backend unit & API tests"
	@echo "  make lint       - Run Ruff linter on backend"
	@echo "  make build      - Build Docker Compose images"
	@echo "  make up         - Start production stack with Docker Compose"
	@echo "  make down       - Stop Docker Compose stack"
	@echo "  make logs       - Follow Docker Compose logs"
	@echo "  make k8s-apply  - Deploy manifests to Kubernetes"
	@echo "  make k8s-delete - Remove Kubernetes resources"

test:
	cd backend && python tests/test_ingestion.py && python tests/test_vectorstore.py && python tests/test_api.py

lint:
	cd backend && ruff check app tests main.py

build:
	docker compose build

up:
	docker compose up -d --build

down:
	docker compose down

logs:
	docker compose logs -f

k8s-apply:
	kubectl apply -f k8s/

k8s-delete:
	kubectl delete -f k8s/
