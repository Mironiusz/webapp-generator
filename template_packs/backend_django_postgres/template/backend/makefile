.PHONY: install lint lint-python format typecheck test coverage deadcode deps security audit check full-check run migrate

PYTHON ?= python
COMPOSE ?= docker compose -f ../docker-compose.yml
TEST_RUN = $(COMPOSE) run --rm --build backend-test
TEST_CLEANUP = $(COMPOSE) rm --stop --force --volumes database-test

install:
	$(PYTHON) -m pip install -e ".[dev]"

lint: lint-python

lint-python:
	$(PYTHON) -m ruff check .
	$(PYTHON) -m ruff format --check .

format:
	$(PYTHON) -m ruff format .
	$(PYTHON) -m ruff check --fix .

typecheck:
	$(PYTHON) -m mypy

test:
	($(TEST_RUN) && $(TEST_CLEANUP)) || ($(TEST_CLEANUP) && exit 1)

coverage:
	($(TEST_RUN) python -m pytest --cov --cov-report=term-missing && $(TEST_CLEANUP)) || ($(TEST_CLEANUP) && exit 1)

deadcode:
	$(PYTHON) -m vulture

deps:
	$(PYTHON) -m deptry .

security:
	$(PYTHON) -m bandit -c pyproject.toml -r .

audit:
	$(PYTHON) -m pip_audit

check: lint typecheck deps

full-check: lint typecheck deps deadcode security audit test

run:
	$(PYTHON) manage.py runserver 127.0.0.1:8000

migrate:
	$(PYTHON) manage.py migrate
