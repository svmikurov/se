# =============================================================================
# Eperemtal API entrypoint commands
# =============================================================================

api-test:  ## Experemntal test API server
	poetry run fastapi dev --entrypoint src.se.entrypoints.api.main:app

# Help
# ====

api-help:
	@echo ""
	@echo "=================================================================="
	@echo "Eperemtal API entrypoint commands help"
	@echo "=================================================================="
	@echo ""
	@printf "$(HELP_FORMAT)" "api-test"		"Run test API server"
	@echo ""