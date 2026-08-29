# 红色异端高达模型下载助手 - 简化版

$outputDir = "D:\photo2print\gundam_models\red_astray"
New-Item -ItemType Directory -Path $outputDir -Force | Out-Null
New-Item -ItemType Directory -Path "$outputDir\official" -Force | Out-Null
New-Item -ItemType Directory -Path "$outputDir\weapons" -Force | Out-Null
New-Item -ItemType Directory -Path "$outputDir\parts" -Force | Out-Null

Write-Host "=====================================" -ForegroundColor Cyan
Write-Host "红色异端高达模型下载助手" -ForegroundColor Yellow
Write-Host "=====================================" -ForegroundColor Cyan
Write-Host ""
Write-Host "下载目录: $outputDir" -ForegroundColor Green
Write-Host ""

Write-Host "即将打开 4 个浏览器标签页..." -ForegroundColor Yellow
Write-Host ""
Write-Host "请在每个页面:" -ForegroundColor White
Write-Host "  1. 选择评分最高的模型" -ForegroundColor Gray
Write-Host "  2. 点击 'Download All Files'" -ForegroundColor Gray
Write-Host "  3. 将下载的 ZIP 解压到对应目录" -ForegroundColor Gray
Write-Host ""

Read-Host "按回车键继续"

Write-Host ""
Write-Host "打开链接 1/4: Red Frame Astray 完整模型" -ForegroundColor Cyan
Start-Process "https://www.thingiverse.com/search?q=red+frame+astray+stl"
Write-Host "  保存到: $outputDir\official\" -ForegroundColor Gray
Start-Sleep -Seconds 3

Write-Host ""
Write-Host "打开链接 2/4: Gerbera Straight 菊一文字刀" -ForegroundColor Cyan
Start-Process "https://www.thingiverse.com/search?q=gerbera+straight"
Write-Host "  保存到: $outputDir\weapons\" -ForegroundColor Gray
Start-Sleep -Seconds 3

Write-Host ""
Write-Host "打开链接 3/4: Gundam Beam Saber 光束剑" -ForegroundColor Cyan
Start-Process "https://www.thingiverse.com/search?q=gundam+beam+saber"
Write-Host "  保存到: $outputDir\weapons\" -ForegroundColor Gray
Start-Sleep -Seconds 3

Write-Host ""
Write-Host "打开链接 4/4: Flight Pack 飞行背包" -ForegroundColor Cyan
Start-Process "https://www.thingiverse.com/search?q=gundam+flight+pack"
Write-Host "  保存到: $outputDir\parts\" -ForegroundColor Gray
Start-Sleep -Seconds 2

Write-Host ""
Write-Host "✓ 所有搜索页面已打开" -ForegroundColor Green
Write-Host ""
Write-Host "下载完成后，运行:" -ForegroundColor Yellow
Write-Host "  cd D:\photo2print" -ForegroundColor Gray
Write-Host "  python compare_models.py" -ForegroundColor Gray
Write-Host ""

Read-Host "按回车键打开下载目录"
explorer $outputDir

Write-Host ""
Write-Host "完成!" -ForegroundColor Green
