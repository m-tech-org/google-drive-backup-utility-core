#!/bin/bash

PROJECT_DIR="${PWD}"

GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m'

echo -e "${GREEN}================================================${NC}"
echo -e "${GREEN}Google Drive Backup Utility (core)${NC}"
echo -e "${GREEN}================================================${NC}"

if [ ! -f "$PROJECT_DIR/.env" ]; then
    echo -e "${YELLOW}Error: $PROJECT_DIR/.env file not found${NC}"
    echo "Please copy $PROJECT_DIR/.env.example to $PROJECT_DIR/.env and configure it"
    exit 1
fi

exec python3 -m app.main
