#!/bin/bash
# Quick setup script for Photo2Print
# For Linux/macOS

set -e

echo "=========================================="
echo "Photo2Print - Quick Setup"
echo "=========================================="
echo ""

# Check Python version
echo "Checking Python version..."
if ! command -v python3.12 &> /dev/null; then
    echo "Error: Python 3.12 not found. Please install Python 3.12+"
    exit 1
fi

PYTHON_VERSION=$(python3.12 --version)
echo "✓ Found: $PYTHON_VERSION"
echo ""

# Check NVIDIA GPU
echo "Checking NVIDIA GPU..."
if ! command -v nvidia-smi &> /dev/null; then
    echo "Warning: nvidia-smi not found. CUDA may not be available."
    read -p "Continue anyway? (y/N) " -n 1 -r
    echo
    if [[ ! $REPLY =~ ^[Yy]$ ]]; then
        exit 1
    fi
else
    GPU_NAME=$(nvidia-smi --query-gpu=name --format=csv,noheader | head -1)
    echo "✓ Found: $GPU_NAME"
fi
echo ""

# Create virtual environment
echo "Creating virtual environment..."
python3.12 -m venv .venv
echo "✓ Virtual environment created"
echo ""

# Activate virtual environment
echo "Activating virtual environment..."
source .venv/bin/activate
echo "✓ Activated"
echo ""

# Upgrade pip
echo "Upgrading pip..."
pip install --upgrade pip -q
echo "✓ Pip upgraded"
echo ""

# Install PyTorch with CUDA
echo "Installing PyTorch with CUDA 12.8..."
echo "(This may take several minutes)"
pip install torch torchvision torchaudio --index-url https://download.pytorch.org/whl/cu128 -q
echo "✓ PyTorch installed"
echo ""

# Install other dependencies
echo "Installing dependencies..."
echo "(This may take 5-10 minutes)"
pip install -r requirements.txt -q
echo "✓ Dependencies installed"
echo ""

# Verify CUDA
echo "Verifying CUDA availability..."
if python -c "import torch; assert torch.cuda.is_available()" 2>/dev/null; then
    echo "✓ CUDA is available"
else
    echo "⚠ CUDA is NOT available. Generation will be slow or fail."
fi
echo ""

# Test imports
echo "Testing imports..."
if python -c "import trimesh, diffusers, mmgp" 2>/dev/null; then
    echo "✓ All imports successful"
else
    echo "⚠ Some imports failed"
fi
echo ""

echo "=========================================="
echo "Setup Complete!"
echo "=========================================="
echo ""
echo "To start the server:"
echo "  source .venv/bin/activate"
echo "  python -m uvicorn app.main:app --host 127.0.0.1 --port 8000"
echo ""
echo "Then open: http://127.0.0.1:8000"
echo ""
echo "For more information, see README.md"
echo ""
