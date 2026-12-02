PYTHON = uv run python
FILE = config.json
FLAKE8_EXCLUDE = .env,.venv,venv,.vscode,__pycache__,.mypy_cache,.git,.tox,build,dist
MYPY_EXCLUDE = '(^|/)(\.env|\.venv|venv|\.vscode|__pycache__|\.mypy_cache|\.git|\.tox|build|dist)(/|$$)'

.PHONY: install run debug clean lint lint-strict test

install:
	@uv sync

test:
	@$(PYTHON) -m unittest discover -s tests -v

run:
	@$(PYTHON) pac-man.py $(FILE)

debug:
	@$(PYTHON) -m pdb pac-man.py $(FILE)

clean:
	@rm -rf __pycache__ .mypy_cache
	@find . -type d -name __pycache__ -exec rm -rf {} +

lint:
	@flake8 . --exclude=$(FLAKE8_EXCLUDE)
	@mypy . --exclude $(MYPY_EXCLUDE) --warn-return-any --warn-unused-ignores --ignore-missing-imports --disallow-untyped-defs --check-untyped-defs

lint-strict:
	@flake8 . --exclude=$(FLAKE8_EXCLUDE)
	@mypy . --exclude $(MYPY_EXCLUDE) --strict

.PHONY: install run debug clean lint lint-strict
