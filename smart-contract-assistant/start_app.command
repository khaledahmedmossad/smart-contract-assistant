#!/bin/bash

# Navigate to the script's directory
cd "$(dirname "$0")"

# Function to recreate venv
create_venv() {
    echo "Creating virtual environment with Python 3.13..."
    if [ -x "/usr/local/bin/python3.13" ]; then
        /usr/local/bin/python3.13 -m venv venv
        echo "Using Python 3.13 from /usr/local/bin/python3.13"
    elif command -v python3.13 &> /dev/null; then
        python3.13 -m venv venv
        echo "Using Python 3.13 from PATH"
    else
        echo "Python 3.13 not found, using default python3..."
        python3 -m venv venv
    fi
}

# Check if venv exists and is the correct version
if [ -d "venv" ]; then
    VENV_PYTHON_VERSION=$(./venv/bin/python3 --version 2>&1)
    if [[ "$VENV_PYTHON_VERSION" != *"3.13"* ]]; then
        echo "⚠️  Detected wrong Python version in venv: $VENV_PYTHON_VERSION"
        echo "♻️  Deleting invalid virtual environment..."
        rm -rf venv
        create_venv
    else
        echo "✅ venv is using Python 3.13"
    fi
else
    create_venv
fi

# Activate virtual environment
source venv/bin/activate

# Check environment status
echo "Running environment check..."
python3 debug_env.py
if [ $? -ne 0 ]; then
    echo "⚠️ Issues detected with environment. Performing clean reinstall..."
    # Force uninstall the weird 1.x versions if present
    pip uninstall -y langchain langchain-community langchain-core langchain-text-splitters langchain-nvidia-ai-endpoints
    pip install -r requirements.txt
    pip install -U langchain-google-genai # Force upgrade for gemini-1.5-flash support
fi 

# Install dependencies if requirements.txt exists
if [ -f "requirements.txt" ]; then
    echo "Checking and installing dependencies..."
    echo "This might take a moment..."
    # Force uninstall bad versions first
    echo "Cleaning up potential bad langchain versions..."
    pip uninstall -y langchain langchain-community langchain-core langchain-text-splitters || true
    
    # Install pinned versions
    pip install -r requirements.txt
    if [ $? -ne 0 ]; then
        echo "ERROR: Failed to install dependencies."
        echo "Please checks your internet connection."
        echo "Press any key to close..."
        read -n 1 -s -r -p ""
        exit 1
    fi
fi

# Setup API Key
python3 setup_api_key.py

# Run the application
echo "Starting Smart Contract Assistant..."
python3 app.py

# Keep terminal open if double-clicked
echo "Application stopped. Press any key to close..."
read -n 1 -s -r -p ""
