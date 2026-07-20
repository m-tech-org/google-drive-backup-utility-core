# Google Drive Backup Utility — core edition
#
# Common usage:
#   make install                 one-time setup (venv + dependencies + .env)
#   make run                     run in foreground
#   make start / make stop       run/stop as background service
#   make logs                    tail the service log
#
# Variables:
#   LINES=<n>                    for `make logs`

SHELL := /bin/bash
PYTHON := venv/bin/python3

.DEFAULT_GOAL := help

.PHONY: help install run start stop restart logs check clean

help: ## Show this help
	@grep -E '^[a-zA-Z_-]+:.*?## ' $(MAKEFILE_LIST) | awk 'BEGIN {FS = ":.*?## "}; {printf "  \033[36m%-15s\033[0m %s\n", $$1, $$2}'

install: ## Create venv, install dependencies, create .env from template
	bash install.sh

run: ## Run in foreground
	bash run.sh

start: ## Start as background service (nohup + PID file)
	bash start.sh

stop: ## Stop the background service
	bash stop.sh

restart: stop start ## Restart the background service

logs: ## Tail the service log (LINES=<n> optional)
	bash tail_log.sh $(LINES)

check: ## Byte-compile all app modules (fast syntax/sanity check)
	find app -name '*.py' -print0 | xargs -0 $(PYTHON) -m py_compile
	@echo "OK: all modules compile"

clean: ## Remove venv, log, and tmp directories
	rm -rf venv log tmp service.pid
