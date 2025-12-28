#!/bin/bash

# Quick Start Script for Landscaping Manager
# This script sets up and runs the application

echo ""
echo "============================================"
echo "   Landscaping Business Manager - Quick Start"
echo "============================================"
echo ""

# Check if Python is installed
if ! command -v python3 &> /dev/null; then
    echo "Error: Python 3 is not installed"
    echo "Please install Python 3.8+ from https://www.python.org/"
    exit 1
fi

# Get script directory
SCRIPT_DIR="$( cd "$( dirname "${BASH_SOURCE[0]}" )" && pwd )"
cd "$SCRIPT_DIR"

# Create virtual environment if it doesn't exist
if [ ! -d "venv" ]; then
    echo "Creating virtual environment..."
    python3 -m venv venv
    if [ $? -ne 0 ]; then
        echo "Error: Failed to create virtual environment"
        exit 1
    fi
fi

# Activate virtual environment
echo "Activating virtual environment..."
source venv/bin/activate

# Install dependencies
echo ""
echo "Installing dependencies..."
cd backend
pip install -r requirements.txt
if [ $? -ne 0 ]; then
    echo "Error: Failed to install dependencies"
    exit 1
fi

# Initialize database
echo ""
echo "Initializing database..."
python -c "from database import init_database; init_database(); print('Database initialized successfully!')"
if [ $? -ne 0 ]; then
    echo "Warning: Database initialization had issues, but continuing..."
fi

# Start the backend
echo ""
echo "============================================"
echo "Starting Backend Server..."
echo "============================================"
echo ""
echo "Backend is running at: http://localhost:5000"
echo ""
echo "Open frontend:"
echo "   macOS: open file:///Users/\$USER/path/to/landscaping-manager/frontend/index.html"
echo "   Or open in browser manually: $SCRIPT_DIR/frontend/index.html"
echo ""
echo "Press Ctrl+C to stop the server"
echo ""

python app.py
