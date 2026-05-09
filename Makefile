.PHONY: dev test lint

dev:
	python -m uvicorn app.main:app --reload --port $${PORT:-3000}

test:
	pytest -q

lint:
	ruff check .
