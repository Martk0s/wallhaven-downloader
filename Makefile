PYTHON := python3
UV := uv
VENV := .venv
SCRIPT := main.py

.PHONY: help install sync run dev clean lint format freeze

help:
	@echo "Available commands:"
	@echo "  make install   - Create virtualenv and install dependencies"
	@echo "  make run       - Run the downloader"
	@echo "  make clean     - Remove cache and virtualenv"

install:
	$(UV) sync

run:
	@$(UV) run $(SCRIPT)

clean:
	rm -rf $(VENV)
	rm -rf .pytest_cache
	rm -rf .ruff_cache
	find . -type d -name "__pycache__" -exec rm -rf {} +
