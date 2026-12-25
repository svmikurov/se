# =============================================================================
# API entrypoint commands
# =============================================================================

api:  ## API server
	poetry run fastapi dev --entrypoint src.se.entrypoints.api.main:app

# Help
# ====

api-help:
	@echo ""
	@echo "=================================================================="
	@echo "API entrypoint commands help"
	@echo "=================================================================="
	@echo ""
	@printf "$(HELP_FORMAT)" "api"		"Run API server"
	@echo ""