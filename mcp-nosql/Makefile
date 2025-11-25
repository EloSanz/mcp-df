.PHONY: help install run test setup check clean

help: ## Mostrar esta ayuda
	@echo "Comandos disponibles:"
	@grep -E '^[a-zA-Z_-]+:.*?## .*$$' $(MAKEFILE_LIST) | awk 'BEGIN {FS = ":.*?## "}; {printf "  \033[36m%-15s\033[0m %s\n", $$1, $$2}'

# Setup commands
setup: ## Configurar el entorno completo (automático)
	./setup.sh

install: ## Instalar dependencias con uv
	uv venv
	. .venv/bin/activate && uv pip install -e ".[dev]"

# Running commands
run: ## Ejecutar el servidor MCP
	uv run python nosql_stdio_server.py

# Testing and checking
test: ## Ejecutar tests con pytest
	uv run pytest tests/

check: ## Verificar configuración completa
	uv run python tests/test_server.py

# Documentation
docs: ## Actualizar instrucciones de la herramienta desde instructions.md
	uv run python update_docs.py

# Maintenance
clean: ## Limpiar entorno virtual y archivos temporales
	rm -rf .venv
	rm -f payload.json out.json
	find . -type d -name __pycache__ -exec rm -rf {} + 2>/dev/null || true

