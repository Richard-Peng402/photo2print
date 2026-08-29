# AI Model Optimization Script
# Run this to optimize your latest generated model

$ErrorActionPreference = "Stop"

Write-Host "=====================================" -ForegroundColor Cyan
Write-Host "AI Model Optimization Tool" -ForegroundColor Yellow
Write-Host "=====================================" -ForegroundColor Cyan
Write-Host ""

Set-Location "D:\photo2print"

Write-Host "Activating virtual environment..." -ForegroundColor Gray
& "D:\photo2print\.venv\Scripts\python.exe" "D:\photo2print\optimize_without_reference.py"

Write-Host ""
Write-Host "Done!" -ForegroundColor Green
Write-Host ""
Read-Host "Press Enter to exit"
