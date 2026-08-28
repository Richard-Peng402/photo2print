@echo off
chcp 65001 >nul
cd /d D:\photo2print\app
set HF_ENDPOINT=https://hf-mirror.com
set HY3DGEN_MODELS=D:\photo2print\models\hy3dgen
echo 正在启动 Photo2Print ...
start "" http://127.0.0.1:8000
..\.venv\Scripts\python.exe -m uvicorn main:app --host 127.0.0.1 --port 8000
pause
