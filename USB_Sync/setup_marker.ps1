# ============================================================
# setup_marker.ps1  -  首次使用：在你的U盘根目录创建识别标记文件
# 之后脚本只要扫到带此标记的U盘，就能自动识别（解决盘符不固定问题）。
# ============================================================
$marker = 'USB_SYNC_MARKER.txt'
$drive = Read-Host "请输入U盘当前盘符（如 E，不含冒号和反斜杠）"
$drive = $drive.Trim().TrimEnd(':').TrimEnd('\')
$path = "${drive}:\$marker"
try {
    New-Item -Path $path -ItemType File -Force | Out-Null
    Write-Host "已在 $path 创建标记文件 '$marker'。" -ForegroundColor Green
    Write-Host "此后该U盘会被自动识别为同步目标，无需关心盘符。" -ForegroundColor Green
} catch {
    Write-Host "创建失败：$_" -ForegroundColor Red
}
Read-Host "按回车退出"
