PYTHON ?= python3.12
.PHONY: install lint format typecheck test coverage generate-data train-retrieval build-index train-ranker serve docker-up docker-down smoke-test benchmark security
install:
	$(PYTHON) -m pip install -e '.[dev]'
lint:
	ruff check .
format:
	ruff format .
typecheck:
	mypy src
test:
	pytest
coverage:
	pytest --cov=recommendation --cov-report=term-missing
generate-data:
	$(PYTHON) -m recommendation.data.generate --users 1000 --items 2000 --events 100000 --seed 42
train-retrieval:
	$(PYTHON) -m recommendation.training.train_retrieval
build-index:
	$(PYTHON) -m recommendation.training.build_index
train-ranker:
	$(PYTHON) -m recommendation.training.train_ranker
serve:
	uvicorn recommendation.api.main:app --host 0.0.0.0 --port 8000
simulate-events:
	$(PYTHON) scripts/simulate_events.py
docker-up:
	docker compose up --build -d
docker-down:
	docker compose down
smoke-test:
	bash scripts/smoke_test.sh
benchmark:
	$(PYTHON) scripts/load_test.py
security:
	pip-audit
