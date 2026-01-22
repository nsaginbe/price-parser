all: format static test

format: ## Format code
	black app
	isort app

format_check: ## Check code formatting
	black --check app
	isort app --check-only

static: ## Run static analysis
	flake8 app
	mypy app

test: ## Run tests
	pytest --cov-report term-missing --cov=app app