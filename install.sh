#!/bin/bash

set -e
PROJECT_DIR=${PWD}

echo "================================================"
echo "Google Drive Backup Utility (core) - Installation"
echo "================================================"

RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m'

if [ "$EUID" -eq 0 ]; then
    echo -e "${YELLOW}Warning: Running as root. Consider running as a regular user.${NC}"
fi

if ! command -v python3 &> /dev/null; then
    echo -e "${RED}Python 3 is not installed. Please install it and re-run this script.${NC}"
    exit 1
fi

PYTHON_VERSION=$(python3 --version 2>&1 | awk '{print $2}')
echo -e "${GREEN}Python version: $PYTHON_VERSION${NC}"

echo -e "${GREEN}Creating virtual environment...${NC}"
python3 -m venv "$PROJECT_DIR/venv"

source "$PROJECT_DIR/venv/bin/activate"

echo -e "${GREEN}Upgrading pip...${NC}"
pip install --upgrade pip

echo -e "${GREEN}Installing Python dependencies...${NC}"
pip install -r "$PROJECT_DIR/requirements.txt"

if [ ! -f "$PROJECT_DIR/.env" ]; then
    echo -e "${YELLOW}Creating $PROJECT_DIR/.env file from template...${NC}"
    cp "$PROJECT_DIR/.env.example" "$PROJECT_DIR/.env"
    echo -e "${YELLOW}Please edit $PROJECT_DIR/.env file with your configuration${NC}"
else
    echo -e "${GREEN}$PROJECT_DIR/.env file already exists${NC}"
fi

echo ""
echo -e "${GREEN}================================================${NC}"
echo -e "${GREEN}Installation completed successfully!${NC}"
echo -e "${GREEN}================================================${NC}"
echo ""
echo "Next steps:"
echo "1. Authenticate with Google Drive (see README.md):"
echo "   cd authenticate && ./start.sh"
echo ""
echo "2. Edit .env with your configuration:"
echo "   nano .env"
echo ""
echo "3. Run the service:"
echo "   ./run.sh"
echo ""
