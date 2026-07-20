#!/bin/bash

# 1. Define the virtual environment directory
VENV_DIR=".venv"

# 2. Check if the virtual environment exists, if not, create it
if [ ! -d "$VENV_DIR" ]; then
    echo "Creating virtual environment..."
    python3 -m venv $VENV_DIR
fi

# 3. Activate the virtual environment
# This works for both macOS and Linux
source $VENV_DIR/bin/activate

# 4. Upgrade pip and install requirements
echo "Checking dependencies..."
pip install --upgrade pip
if [ -f "requirements.txt" ]; then
    pip install -r requirements.txt
else
    # Fallback if requirements.txt is missing
    pip install google-api-python-client google-auth-httplib2 google-auth-oauthlib
fi

# 5. Run the application
echo "Starting Google Drive Backup..."
python3 -m main

# 6. Deactivate (optional, since the script is ending)
deactivate