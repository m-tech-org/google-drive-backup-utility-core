# common.mk
# Shared basics for both editions' Makefiles: interpreter/venv defaults,
# default goal, and the self-documenting `help` target (the ':.*?## '
# convention below is what both Makefiles rely on for their target docs).

SHELL := /bin/bash
PYTHON := venv/bin/python3

.DEFAULT_GOAL := help

help: ## Show this help
	@grep -hE '^[a-zA-Z_-]+:.*?## ' $(MAKEFILE_LIST) | awk 'BEGIN {FS = ":.*?## "}; {printf "  \033[36m%-15s\033[0m %s\n", $$1, $$2}'
