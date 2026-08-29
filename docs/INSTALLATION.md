# Installation Guide

Complete installation instructions for Photo2Print.

## Table of Contents

- [System Requirements](#system-requirements)
- [Quick Start](#quick-start)
- [Detailed Installation](#detailed-installation)
- [Verification](#verification)
- [Troubleshooting](#troubleshooting)
- [GPU Setup](#gpu-setup)

---

## System Requirements

### Minimum Requirements

- **OS**: Windows 10/11 or Linux (Ubuntu 20.04+)
- **GPU**: NVIDIA RTX 3060 (8GB VRAM)
- **RAM**: 16GB
- **Storage**: 20GB free space
- **Python**: 3.12+
- **CUDA**: 12.8

### Recommended Requirements

- **GPU**: RTX 4070 (12GB VRAM) or better
- **RAM**: 32GB
- **Storage**: 50GB SSD
- **Internet**: For model downloads (~7GB)

### Compatibility

✅ **Tested Configurations**:
- RTX 5060 Laptop 8GB + Windows 11 + Python 3.12
- RTX 4090 24GB + Ubuntu 22.04 + Python 3.12
- RTX 3090 24GB + Windows 11 + Python 3.11

❌ **Not Supported**:
- AMD GPUs (requires CUDA)
- GPUs < 8GB VRAM
- Python < 3.11

---

## Quick Start

### Windows

```powershell
# 1. Install Python 3.12
# Download from: https://www.python.org/downloads/

# 2. Install CUDA 12.8
# Download from: https://developer.nvidia.com/cuda-downloads

# 3. Clone repository
git clone https://github.com/yourusername/photo2print.git
cd photo2print

# 4. Create virtual environment
python -m venv .venv
.\.venv\Scripts\activate

# 5. Install dependencies
pip install -r requirements.txt

# 6. Start server
python -m uvicorn app.main:app --host 127.0.0.1 --port 8000

# 7. Open browser
# Navigate to http://127.0.0.1:8000
```

### Linux

```bash
# 1. Install Python 3.12
sudo apt update
sudo apt install python3.12 python3.12-venv

# 2. Install CUDA 12.8
# Follow: https://developer.nvidia.com/cuda-downloads

# 3. Clone repository
git clone https://github.com/yourusername/photo2print.git
cd photo2print

# 4. Create virtual environment
python3.12 -m venv .venv
source .venv/bin/activate

# 5. Install dependencies
pip install -r requirements.txt

# 6. Start server
python -m uvicorn app.main:app --host 127.0.0.1 --port 8000

# 7. Open browser
# Navigate to http://127.0.0.1:8000
```

---

## Detailed Installation

### Step 1: Install Python

#### Windows

1. Download Python 3.12 from https://www.python.org/downloads/
2. Run installer
3. ✅ Check "Add Python to PATH"
4. Click "Install Now"
5. Verify:
   ```powershell
   python --version
   # Should output: Python 3.12.x
   ```

#### Linux

```bash
sudo apt update
sudo apt install python3.12 python3.12-venv python3.12-dev
python3.12 --version
```

### Step 2: Install CUDA Toolkit

#### Windows

1. Download CUDA 12.8 from https://developer.nvidia.com/cuda-downloads
2. Run installer (select "Express" installation)
3. Verify:
   ```powershell
   nvcc --version
   nvidia-smi
   ```

#### Linux

```bash
# Ubuntu 22.04
wget https://developer.download.nvidia.com/compute/cuda/repos/ubuntu2204/x86_64/cuda-ubuntu2204.pin
sudo mv cuda-ubuntu2204.pin /etc/apt/preferences.d/cuda-repository-pin-600
wget https://developer.download.nvidia.com/compute/cuda/12.8.0/local_installers/cuda-repo-ubuntu2204-12-8-local_12.8.0-560.35.03-1_amd64.deb
sudo dpkg -i cuda-repo-ubuntu2204-12-8-local_12.8.0-560.35.03-1_amd64.deb
sudo cp /var/cuda-repo-ubuntu2204-12-8-local/cuda-*-keyring.gpg /usr/share/keyrings/
sudo apt-get update
sudo apt-get -y install cuda-toolkit-12-8

# Verify
nvcc --version
nvidia-smi
```

### Step 3: Clone Repository

```bash
git clone https://github.com/yourusername/photo2print.git
cd photo2print
```

Or download ZIP:
1. Visit https://github.com/yourusername/photo2print
2. Click "Code" → "Download ZIP"
3. Extract to desired location

### Step 4: Create Virtual Environment

**Why?** Isolates dependencies from system Python.

```bash
# Windows
python -m venv .venv
.\.venv\Scripts\activate

# Linux
python3.12 -m venv .venv
source .venv/bin/activate
```

You should see `(.venv)` in your prompt.

### Step 5: Install Dependencies

```bash
# Upgrade pip first
pip install --upgrade pip

# Install PyTorch with CUDA support
pip install torch torchvision torchaudio --index-url https://download.pytorch.org/whl/cu128

# Install other dependencies
pip install -r requirements.txt
```

**This will take 5-10 minutes** depending on your internet speed.

### Step 6: Verify Installation

```bash
# Test PyTorch CUDA
python -c "import torch; print(f'CUDA available: {torch.cuda.is_available()}')"
# Should output: CUDA available: True

# Test imports
python -c "import trimesh, diffusers, mmgp; print('All imports OK')"
# Should output: All imports OK
```

### Step 7: Download Models (Optional)

Models are downloaded automatically on first use, but you can pre-download:

```bash
python -c "from huggingface_hub import snapshot_download; snapshot_download('tencent/Hunyuan3D-2', subfolder='hunyuan3d-dit-v2-0')"
```

**Size**: ~7GB  
**Time**: 10-30 minutes depending on connection

### Step 8: Start Server

```bash
python -m uvicorn app.main:app --host 127.0.0.1 --port 8000
```

Wait for:
```
[ShapeEngine] ✓ mmgp 优化成功
INFO:     Application startup complete.
INFO:     Uvicorn running on http://127.0.0.1:8000
```

**First startup**: 30-60 seconds (model loading)  
**Subsequent starts**: 5-10 seconds

### Step 9: Open Web Interface

Navigate to: http://127.0.0.1:8000

You should see the Photo2Print interface.

---

## Verification

### Test Generation

1. Open web interface
2. Upload a test image (or use `examples/single_view.jpg`)
3. Click "Generate 3D Model"
4. Wait 8-13 minutes
5. Download and open STL in a viewer

### Verify Output

Check `outputs/` directory:
```
outputs/
└── {task_id}/
    ├── raw.glb       # Should exist, ~2-5 MB
    ├── model.stl     # Should exist, ~1-2 MB
    ├── model.3mf     # Should exist
    └── model.glb     # Should exist
```

### Run Tests

```bash
# Install dev dependencies
pip install -r requirements-dev.txt

# Run tests
pytest tests/

# Expected output: All tests passed
```

---

## Troubleshooting

### CUDA Not Available

**Symptom**: `CUDA available: False`

**Solutions**:
1. Check NVIDIA driver:
   ```bash
   nvidia-smi
   ```
   If error, update driver from https://www.nvidia.com/drivers

2. Reinstall PyTorch:
   ```bash
   pip uninstall torch torchvision torchaudio
   pip install torch torchvision torchaudio --index-url https://download.pytorch.org/whl/cu128
   ```

3. Verify CUDA installation:
   ```bash
   nvcc --version
   ```

### Out of Memory (OOM)

**Symptom**: `CUDA out of memory`

**Solutions**:
1. Lower resolution in `app/pipeline.py`:
   ```python
   self.octree_resolution = 256  # Instead of 384
   ```

2. Reduce steps:
   ```python
   self.num_steps = 30  # Instead of 50
   ```

3. Close other GPU applications

4. Restart Python to clear VRAM

### Model Download Fails

**Symptom**: `HfHubHTTPError` or timeout

**Solutions**:
1. Check internet connection
2. Retry with manual download:
   ```bash
   huggingface-cli download tencent/Hunyuan3D-2
   ```
3. Use mirror (China):
   ```bash
   export HF_ENDPOINT=https://hf-mirror.com
   ```

### Import Errors

**Symptom**: `ModuleNotFoundError`

**Solutions**:
1. Verify virtual environment is activated
2. Reinstall dependencies:
   ```bash
   pip install -r requirements.txt --force-reinstall
   ```

### Server Won't Start

**Symptom**: Port already in use

**Solutions**:
1. Change port:
   ```bash
   python -m uvicorn app.main:app --port 8001
   ```

2. Kill existing process:
   ```bash
   # Windows
   netstat -ano | findstr :8000
   taskkill /PID <PID> /F
   
   # Linux
   lsof -ti:8000 | xargs kill -9
   ```

### Slow Generation

**Symptom**: Takes > 20 minutes

**Possible causes**:
- CPU mode (CUDA not enabled)
- Insufficient VRAM (swapping to system RAM)
- Background processes using GPU

**Check**:
```python
python -c "import torch; print(torch.cuda.get_device_name(0))"
```

---

## GPU Setup

### Verify GPU

```bash
nvidia-smi
```

Should show:
- GPU name
- Driver version
- CUDA version
- Memory usage

### Optimize Performance

**Windows**:
1. Set "High Performance" power plan
2. Disable GPU power throttling in NVIDIA Control Panel
3. Update to latest Game Ready Driver

**Linux**:
```bash
# Set performance mode
sudo nvidia-smi -pm 1

# Set max power
sudo nvidia-smi -pl 250  # Adjust to your GPU's TDP
```

### Multi-GPU Setup

To use specific GPU:

```python
# app/pipeline.py
import os
os.environ["CUDA_VISIBLE_DEVICES"] = "0"  # Use GPU 0
```

Or via command line:
```bash
CUDA_VISIBLE_DEVICES=0 python -m uvicorn app.main:app
```

---

## Docker Installation (Coming Soon)

```bash
# Build image
docker build -t photo2print .

# Run container
docker run -p 8000:8000 --gpus all photo2print
```

---

## Uninstallation

```bash
# 1. Deactivate virtual environment
deactivate

# 2. Remove directory
rm -rf photo2print/  # Linux
rmdir /s photo2print  # Windows

# 3. (Optional) Remove models cache
rm -rf ~/.cache/huggingface/
```

---

## Next Steps

After installation:

1. Read [README.md](../README.md) for usage
2. Try the examples in `examples/`
3. Optimize your outputs with [OPTIMIZATION.md](OPTIMIZATION.md)
4. Check [TROUBLESHOOTING.md](TROUBLESHOOTING.md) for issues

---

## Getting Help

- 📖 [Documentation](../README.md)
- 💬 [Discussions](https://github.com/yourusername/photo2print/discussions)
- 🐛 [Issues](https://github.com/yourusername/photo2print/issues)
