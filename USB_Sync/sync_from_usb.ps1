# ============================================================
# sync_from_usb.ps1  -  U盘 -> 硬盘 同步（更新模式，手动触发）
# 仅把U盘上"新增/修改"的文件复制回硬盘，不删除硬盘多余文件，
# 因此不会因U盘误删而把硬盘也删掉（防误删传播）。
# 注意：这是"需要时"才跑的反向同步，不要天天自动跑。
# ============================================================
$ErrorActionPreference = 'Stop'

# ---- 读取 config.txt ----
$configPath = Join-Path $PSScriptRoot 'config.txt'
$config = @{}
if (Test-Path $configPath) {
    foreach ($line in (Get-Content $configPath)) {
        if ($line -match '^\s*([^=#]+?)\s*=\s*(.*)\s*$') {
            $key = $Matches[1].Trim()
            $config[$key] = $Matches[2]
        }
    }
}

$src = $config['SRC_DIR']
$usbSubdir = $config['USB_SUBDIR']
$marker = if ($config['MARKER']) { $config['MARKER'] } else { 'USB_SYNC_MARKER.txt' }
$ffsExe = $config['FFS_EXE']

if (-not $src -or -not (Test-Path $src)) {
    Write-Host "[错误] config.txt 中的 SRC_DIR 未设置或不存在: '$src'" -ForegroundColor Red
    Read-Host "按回车退出"
    exit 1
}

# ---- 探测 FreeFileSync ----
if (-not $ffsExe -or -not (Test-Path $ffsExe)) {
    $candidates = @(
        "$env:ProgramFiles\FreeFileSync\FreeFileSync.exe",
        "${env:ProgramFiles(x86)}\FreeFileSync\FreeFileSync.exe",
        "$env:LOCALAPPDATA\Programs\FreeFileSync\FreeFileSync.exe"
    )
    $ffsExe = $candidates | Where-Object { $_ -and (Test-Path $_) } | Select-Object -First 1
}
if (-not $ffsExe) {
    Write-Host "[错误] 未找到 FreeFileSync。请先安装，或在 config.txt 的 FFS_EXE 填写其路径。" -ForegroundColor Red
    Read-Host "按回车退出"
    exit 1
}

# ---- 探测U盘（优先可移动盘含标记；退而求其次扫所有盘） ----
$usb = $null
foreach ($d in [System.IO.DriveInfo]::GetDrives()) {
    if ($d.DriveType -eq 'Removable' -and $d.IsReady) {
        if (Test-Path (Join-Path $d.Root $marker)) { $usb = $d.Root.TrimEnd('\'); break }
    }
}
if (-not $usb) {
    foreach ($d in [System.IO.DriveInfo]::GetDrives()) {
        if ($d.IsReady -and (Test-Path (Join-Path $d.Root $marker))) { $usb = $d.Root.TrimEnd('\'); break }
    }
}
if (-not $usb) {
    Write-Host "[错误] 未找到带 '$marker' 的U盘。请先运行 setup_marker.bat 在U盘根创建标记文件。" -ForegroundColor Red
    Read-Host "按回车退出"
    exit 1
}

$dst = if ($usbSubdir) { "$usb\$usbSubdir" } else { $usb }
if (-not (Test-Path $dst)) { New-Item -ItemType Directory -Path $dst | Out-Null }

# ---- 动态生成临时的 .ffs_batch ----
# 方向反转：Left=U盘($usb)，Right=硬盘($src)，仍用 Update（不删目标多余）
$template = @'
<?xml version="1.0" encoding="UTF-8"?>
<FreeFileSync XmlFormat="1">
    <DirectorySynchronization>
        <Variant>Update</Variant>
        <Comparison>
            <TimeSpan>0</TimeSpan>
            <Size>1</Size>
        </Comparison>
        <HandleError>Ignore</HandleError>
        <Left>
            <Base>
                <Folder>%SRC%</Folder>
            </Base>
        </Left>
        <Right>
            <Base>
                <Folder>%DST%</Folder>
            </Base>
        </Right>
        <Versioning>
            <Style>RecycleBin</Style>
        </Versioning>
    </DirectorySynchronization>
</FreeFileSync>
'@
$tmp = Join-Path $env:TEMP ("sync_usb_to_hdd_" + [guid]::NewGuid().ToString('N') + ".ffs_batch")
$template -replace '%SRC%', $usb -replace '%DST%', $src | Set-Content -Encoding UTF8 $tmp

Write-Host "同步方向：U盘 [$usb]  -->  硬盘 [$src]" -ForegroundColor Cyan
Write-Host "模式：更新（不删硬盘多余文件，防误删传播）" -ForegroundColor Cyan
& $ffsExe $tmp
Remove-Item $tmp -Force -ErrorAction SilentlyContinue
Write-Host "完成。" -ForegroundColor Green
Read-Host "按回车退出"
