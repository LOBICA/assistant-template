POETRY ?= poetry
SRC_DIRS := assistant_template tests

.PHONY: help install lock update format lint test clean

help:
	@printf "Available targets:\n"
	@printf "  install        Install project dependencies (poetry install)\n"
	@printf "  lock           Update poetry.lock\n"
	@printf "  update         Update dependencies\n"
	@printf "  format         Run code formatters (black, isort)\n"
	@printf "  lint           Run linter (black/isort check, flake8)\n"
	@printf "  test           Run pytest\n"
	@printf "  clean          Remove build/test caches\n"

install:
	$(POETRY) install

lock:
	$(POETRY) lock --no-update

update:
	$(POETRY) update

format:
	$(POETRY) run black $(SRC_DIRS)
	$(POETRY) run isort $(SRC_DIRS)

lint:
	$(POETRY) run black --check $(SRC_DIRS)
	$(POETRY) run isort --check $(SRC_DIRS)
	$(POETRY) run flake8 $(SRC_DIRS)
	@echo "Linting completed."

test:
	$(POETRY) run pytest

clean:
	@find . -type d -name "__pycache__" -print0 | xargs -0 -r rm -rf
	@rm -rf .pytest_cache build dist htmlcov .mypy_cache .ruff_cache coverage.xml
