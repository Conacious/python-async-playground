# Makefile for async_playground

# --- Config ---------------------------------------------------------

VENV_DIR := .venv
PYTHON   := $(VENV_DIR)/bin/python
PIP      := $(VENV_DIR)/bin/pip

# On some systems (e.g. Windows with Make), you might want:
# PYTHON := python
# PIP    := pip

# Default target
.PHONY: help
help:
	@echo "Available targets:"
	@echo "  make venv         - Create virtual environment in $(VENV_DIR)"
	@echo "  make deps         - Install project + dev dependencies"
	@echo "  make format       - Format code with black"
	@echo "  make lint         - Lint code with ruff"
	@echo "  make typecheck    - Type-check with mypy"
	@echo "  make test         - Run tests with pytest"
	@echo "  make check        - Run lint + typecheck + tests (no formatting)"
	@echo "  make cli-http     - Run CLI demo (HTTP mode)"
	@echo "  make cli-sleep    - Run CLI demo (sleep mode)"
	@echo "  make cli-blocking - Run CLI demo (blocking CPU demo)"
	@echo "  make api          - Run FastAPI app with uvicorn"
	@echo "  make scripts      - List helper scripts"

# --- Environment & dependencies ------------------------------------

.PHONY: venv
venv:
	@test -d $(VENV_DIR) || (echo "Creating venv in $(VENV_DIR)"; python -m venv $(VENV_DIR))
	@echo "Virtualenv ready at $(VENV_DIR)"

.PHONY: deps
deps: venv
	$(PIP) install -e ".[dev]"

# --- Code quality ---------------------------------------------------

.PHONY: format
format: venv
	$(PYTHON) -m black src tests

.PHONY: lint
lint: venv
	$(PYTHON) -m ruff src tests

.PHONY: typecheck
typecheck: venv
	$(PYTHON) -m mypy src tests

.PHONY: test
test: venv
	$(PYTHON) -m pytest

.PHONY: check
check: lint typecheck test

# --- Run demos ------------------------------------------------------

.PHONY: cli-http
cli-http: venv
	$(PYTHON) -m async_playground --mode http

.PHONY: cli-sleep
cli-sleep: venv
	$(PYTHON) -m async_playground --mode sleep

.PHONY: cli-blocking
cli-blocking: venv
	$(PYTHON) -m async_playground --mode blocking

# --- Run API --------------------------------------------------------

.PHONY: api
api: venv
	$(PYTHON) -m uvicorn async_playground.api:app --reload

# --- Scripts helper -------------------------------------------------

.PHONY: scripts
scripts:
	@echo "Helper scripts (run from project root):"
	@echo "  ./scripts/call_fetch.sh URL [URL ...]"
	@echo "  ./scripts/start_job.sh URL [URL ...]"
	@echo "  ./scripts/check_job.sh JOB_ID"

# --- Docker ---------------------------------------------------------

IMAGE_NAME ?= async-playground
IMAGE_TAG  ?= latest

.PHONY: docker-build
docker-build:
	docker build -t $(IMAGE_NAME):$(IMAGE_TAG) .

.PHONY: docker-run
docker-run:
	docker run --rm -p 8000:8000 --env-file .env $(IMAGE_NAME):$(IMAGE_TAG)

.PHONY: docker-shell
docker-shell:
	docker run --rm -it --entrypoint /bin/bash $(IMAGE_NAME):$(IMAGE_TAG)
