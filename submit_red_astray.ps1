# 自动提交红色异端高达八方向图生成任务

$imgDir = "D:\photo2print\test_red_astray"
$images = Get-ChildItem $imgDir -Filter *.png | Sort-Object Name

if ($images.Count -eq 0) {
    Write-Host "错误：未找到图片" -ForegroundColor Red
    exit 1
}

Write-Host "找到 $($images.Count) 张图片，准备提交..." -ForegroundColor Cyan

# 构建 multipart/form-data 请求
$boundary = [System.Guid]::NewGuid().ToString()
$bodyLines = @()

# 添加图片文件
foreach ($img in $images) {
    $fileContent = [System.IO.File]::ReadAllBytes($img.FullName)
    $bodyLines += "--$boundary"
    $bodyLines += "Content-Disposition: form-data; name=`"files`"; filename=`"$($img.Name)`""
    $bodyLines += "Content-Type: image/png"
    $bodyLines += ""
    $bodyLines += [System.Text.Encoding]::GetEncoding("iso-8859-1").GetString($fileContent)
}

# 添加参数
$bodyLines += "--$boundary"
$bodyLines += "Content-Disposition: form-data; name=`"size_mm`""
$bodyLines += ""
$bodyLines += "100"

$bodyLines += "--$boundary"
$bodyLines += "Content-Disposition: form-data; name=`"flatten`""
$bodyLines += ""
$bodyLines += "true"

$bodyLines += "--$boundary--"

$body = $bodyLines -join "`r`n"

try {
    $response = Invoke-RestMethod -Uri "http://127.0.0.1:8000/api/generate" `
        -Method Post `
        -ContentType "multipart/form-data; boundary=$boundary" `
        -Body ([System.Text.Encoding]::GetEncoding("iso-8859-1").GetBytes($body))

    $jobId = $response.job_id
    Write-Host "`n✓ 任务已提交：$jobId" -ForegroundColor Green
    Write-Host "预计耗时：5-8 分钟（多视角重建）" -ForegroundColor Yellow
    Write-Host "`n查询进度：http://127.0.0.1:8000/api/status/$jobId"
    Write-Host "网页查看：http://127.0.0.1:8000`n"

    return $jobId
} catch {
    Write-Host "提交失败：$($_.Exception.Message)" -ForegroundColor Red
    exit 1
}
