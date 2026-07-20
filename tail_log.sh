#!/bin/bash

LINE=$1

source venv/bin/activate
if [ -n "$LINE" ]; then
  python3 log_reader.py "$LINE"
else
  python3 log_reader.py
fi
