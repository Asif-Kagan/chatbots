#!/bin/bash

export PYTHONPATH="${PYTHONPATH}:$(pwd)"

if [ ! -f .env ]; then
    echo "Error: .env file not found. Please copy .env.example to .env and configure it."
    exit 1
fi

uvicorn app.main:app --reload --host 0.0.0.0 --port 8000

