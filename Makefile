.PHONY: build test deploy clean help

help:
	@echo "Available targets:"
	@echo "  build    - Build all Docker images"
	@echo "  test     - Run all tests"
	@echo "  deploy   - Deploy to Kubernetes"
	@echo "  clean    - Clean build artifacts"
	@echo "  start    - Start services with Docker Compose"
	@echo "  stop     - Stop Docker Compose services"

build:
	docker-compose build

test:
	pytest tests/ -v

test-unit:
	pytest tests/test_indexer.py tests/test_query.py -v

test-integration:
	pytest tests/test_performance.py -v

deploy:
	kubectl apply -f k8s/

start:
	docker-compose up -d

stop:
	docker-compose down

clean:
	find . -type d -name __pycache__ -exec rm -r {} + 2>/dev/null || true
	find . -type f -name "*.pyc" -delete
	find . -type d -name "*.egg-info" -exec rm -r {} + 2>/dev/null || true
	rm -rf services/query/build
	rm -rf services/ranking/build
	docker-compose down -v

logs:
	docker-compose logs -f

