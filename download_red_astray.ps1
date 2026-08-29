# 红色异端高达模型下载脚本
# 自动打开浏览器并创建下载目录

$outputDir = "D:\photo2print\gundam_models\red_astray"
New-Item -ItemType Directory -Path $outputDir -Force | Out-Null

Write-Host "=====================================" -ForegroundColor Cyan
Write-Host "红色异端高达模型下载助手" -ForegroundColor Yellow
Write-Host "=====================================" -ForegroundColor Cyan
Write-Host ""

# 创建分类目录
$categories = @{
    "official" = "官方设计"
    "fanmade" = "同人作品"
    "weapons" = "武器配件"
    "parts" = "零件备件"
}

foreach ($cat in $categories.Keys) {
    New-Item -ItemType Directory -Path "$outputDir\$cat" -Force | Out-Null
}

Write-Host "📁 下载目录已创建:" -ForegroundColor Green
Write-Host "   $outputDir" -ForegroundColor White
Write-Host ""

# 推荐链接列表（精选红色异端）
$links = @(
    @{
        Name = "Red Frame Astray 完整模型"
        URL = "https://www.thingiverse.com/search?q=red+frame+astray`&type=things`&sort=popular"
        Category = "official"
        Description = "搜索页面，选择评分最高的完整模型"
    },
    @{
        Name = "Gerbera Straight 菊一文字刀"
        URL = "https://www.thingiverse.com/search?q=gerbera+straight+gundam`&type=things"
        Category = "weapons"
        Description = "红色异端的标志性长刀"
    },
    @{
        Name = "Gundam Beam Saber 光束剑"
        URL = "https://www.thingiverse.com/search?q=gundam+beam+saber`&type=things"
        Category = "weapons"
        Description = "通用光束剑，可配备多种机体"
    },
    @{
        Name = "Flight Pack 飞行背包"
        URL = "https://www.thingiverse.com/search?q=gundam+flight+pack`&type=things"
        Category = "parts"
        Description = "背包组件"
    }
)

Write-Host "📦 推荐模型列表:" -ForegroundColor Yellow
Write-Host ""

$index = 1
foreach ($link in $links) {
    Write-Host "[$index] $($link.Name)" -ForegroundColor Cyan
    Write-Host "    分类: $($categories[$link.Category])" -ForegroundColor Gray
    Write-Host "    描述: $($link.Description)" -ForegroundColor Gray
    Write-Host "    保存到: $outputDir\$($link.Category)\" -ForegroundColor DarkGray
    Write-Host ""
    $index++
}

Write-Host "=====================================" -ForegroundColor Cyan
Write-Host "📥 下载步骤:" -ForegroundColor Yellow
Write-Host "=====================================" -ForegroundColor Cyan
Write-Host ""
Write-Host "1. 按任意键打开浏览器" -ForegroundColor White
Write-Host "2. 在搜索结果中选择评分最高的模型" -ForegroundColor White
Write-Host "3. 点击 'Download All Files'" -ForegroundColor White
Write-Host "4. 将下载的 ZIP 解压到对应目录" -ForegroundColor White
Write-Host ""

Read-Host "按回车键开始"

Write-Host ""
Write-Host "正在打开浏览器..." -ForegroundColor Green
Write-Host ""

foreach ($link in $links) {
    Write-Host "➤ $($link.Name)" -ForegroundColor Cyan
    Start-Process $link.URL
    Write-Host "  保存到: $outputDir\$($link.Category)\" -ForegroundColor Gray
    Start-Sleep -Seconds 2
}

Write-Host ""
Write-Host "✓ 所有搜索页面已打开" -ForegroundColor Green
Write-Host ""
Write-Host "=====================================" -ForegroundColor Cyan
Write-Host "💡 下载技巧:" -ForegroundColor Yellow
Write-Host "=====================================" -ForegroundColor Cyan
Write-Host ""
Write-Host "• 选择标注 'Tested' 或 'Featured' 的模型" -ForegroundColor White
Write-Host "• 查看 'Makes' 数量（制作次数多说明质量好）" -ForegroundColor White
Write-Host "• 阅读评论了解打印难度" -ForegroundColor White
Write-Host "• 检查是否包含 .stl 文件" -ForegroundColor White
Write-Host ""

Write-Host "按回车键打开下载目录..." -ForegroundColor Yellow
Read-Host

explorer $outputDir

Write-Host ""
Write-Host "=====================================" -ForegroundColor Cyan
Write-Host "🔧 下一步:" -ForegroundColor Yellow
Write-Host "=====================================" -ForegroundColor Cyan
Write-Host ""
Write-Host "下载完成后，运行:" -ForegroundColor White
Write-Host "  cd D:\photo2print" -ForegroundColor Gray
Write-Host "  python compare_models.py" -ForegroundColor Gray
Write-Host ""
Write-Host "或在 Blender 中打开对比" -ForegroundColor White
Write-Host ""
