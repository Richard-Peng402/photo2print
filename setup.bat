@echo off
REM Quick setup script for Photo2Print
REM For Windows

echo ==========================================
echo Photo2Print - Quick Setup
echo ==========================================
echo.

REM Check Python
echo Checking Python version...
python --version >nul 2>&1
if %errorlevel% neq 0 (
    echo Error: Python not found. Please install Python 3.12+
    pause
    exit /b 1
)

for /f "tokens=*" %%i in ('python --version') do set PYTHON_VERSION=%%i
echo [OK] Found: %PYTHON_VERSION%
echo.

REM Check NVIDIA GPU
echo Checking NVIDIA GPU...
nvidia-smi >nul 2>&1
if %errorlevel% neq 0 (
    echo Warning: nvidia-smi not found. CUDA may not be available.
    set /p CONTINUE="Continue anyway? (y/N): "
    if /i not "%CONTINUE%"=="y" exit /b 1
) else (
    for /f "tokens=*" %%i in ('nvidia-smi --query-gpu=name --format=csv,noheader') do set GPU_NAME=%%i
    echo [OK] Found: %GPU_NAME%
)
echo.

REM Create virtual environment
echo Creating virtual environment...
python -m venv .venv
echo [OK] Virtual environment created
echo.

REM Activate virtual environment
echo Activating virtual environment...
call .venv\Scripts\activate.bat
echo [OK] Activated
echo.

REM Upgrade pip
echo Upgrading pip...
python -m pip install --upgrade pip --quiet
echo [OK] Pip upgraded
echo.

REM Install PyTorch with CUDA
echo Installing PyTorch with CUDA 12.8...
echo (This may take several minutes)
pip install torch torchvision torchaudio --index-url https://download.pytorch.org/whl/cu128 --quiet
echo [OK] PyTorch installed
echo.

REM Install other dependencies
echo Installing dependencies...
echo (This may take 5-10 minutes)
pip install -r requirements.txt --quiet
echo [OK] Dependencies installed
echo.

REM Verify CUDA
echo Verifying CUDA availability...
python -c "import torch; exit(0 if torch.cuda.is_available() else 1)" >nul 2>&1
if %errorlevel% equ 0 (
    echo [OK] CUDA is available
) else (
    echo [WARNING] CUDA is NOT available. Generation will be slow or fail.
)
echo.

REM Test imports
echo Testing imports...
python -c "import trimesh, diffusers, mmgp" >nul 2>&1
if %errorlevel% equ 0 (
    echo [OK] All imports successful
) else (
    echo [WARNING] Some imports failed
)
echo.

echo ==========================================
echo Setup Complete!
echo ==========================================
echo.
echo To start the server:
echo   .venv\Scripts\activate
echo   python -m uvicorn app.main:app --host 127.0.0.1 --port 8000
echo.
echo Then open: http://127.0.0.1:8000
echo.
echo For more information, see README.md
echo.
pause
