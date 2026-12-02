.PHONY: up down data train gate serve replay drift retrain rollback demo test lint loadtest
up:
	docker compose up -d mlflow

down:
	docker compose down

data:
	@echo "TODO: download C-MAPSS (block 0-1)"

train:
	@echo "TODO: dvc repro (block 3-5)"

gate:
	@echo "TODO: promotion gate (block 5-6)"

rollback:
	@echo "TODO: champion <- previous (block 5-6)"

serve:
	@echo "TODO: start API (block 6-8)"

replay:
	@echo "TODO: replay client (block 8-9)"

drift:
	@echo "TODO: drift check (block 9-11)"

retrain:
	@echo "TODO: retrain on FD001+FD002, then gate (block 9-11)"

loadtest:
	@echo "TODO: locust (block 13-14)"

demo:
	@echo "TODO: full loop end to end (block 16-18)"

test:
	uv run pytest

lint:
	uv run ruff check .
