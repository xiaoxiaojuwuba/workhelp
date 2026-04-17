# 重新创建虚拟环境并安装依赖
# 使用方式: .\setup.ps1

$ErrorActionPreference = "Stop"

Write-Host "=== 清理旧虚拟环境 ===" -ForegroundColor Cyan
if (Test-Path ".\venv") {
    Remove-Item -Recurse -Force ".\venv"
    Write-Host "已删除旧虚拟环境" -ForegroundColor Green
}

Write-Host "`n=== 创建新虚拟环境 ===" -ForegroundColor Cyan
python -m venv venv
Write-Host "虚拟环境创建成功" -ForegroundColor Green

Write-Host "`n=== 安装依赖 ===" -ForegroundColor Cyan
& ".\venv\Scripts\python.exe" -m pip install --upgrade pip
& ".\venv\Scripts\python.exe" -m pip install -e ".[dev]"

Write-Host "`n=== 安装完成 ===" -ForegroundColor Green
Write-Host "使用以下命令激活虚拟环境:" -ForegroundColor Yellow
Write-Host "  .\venv\Scripts\Activate.ps1" -ForegroundColor White
Write-Host "`n然后运行:" -ForegroundColor Yellow
Write-Host "  workh --help" -ForegroundColor White
