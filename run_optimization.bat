@echo off
echo =====================================
echo AI 模型优化工具
echo =====================================
echo.

cd /d D:\photo2print
call .venv\Scripts\activate.bat

echo 正在优化最新生成的模型...
echo.

python optimize_without_reference.py

echo.
echo 完成！按任意键退出...
pause > nul
