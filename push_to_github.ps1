# GitHub 推送腳本
# 使用方式: .\push_to_github.ps1

Write-Host "`n=== GitHub 推送腳本 ===" -ForegroundColor Cyan
Write-Host ""

# 檢查 Git 是否安裝
try {
    $gitVersion = git --version 2>&1
    Write-Host "✅ Git 已安裝: $gitVersion" -ForegroundColor Green
} catch {
    Write-Host "❌ Git 未安裝或不在 PATH 中" -ForegroundColor Red
    Write-Host "請先安裝 Git: https://git-scm.com/download/win" -ForegroundColor Yellow
    exit 1
}

# 檢查是否已經初始化 Git 倉庫
if (-not (Test-Path .git)) {
    Write-Host "`n初始化 Git 倉庫..." -ForegroundColor Yellow
    git init
}

# 檢查遠程倉庫
$remoteExists = git remote get-url origin 2>$null
if ($LASTEXITCODE -ne 0) {
    Write-Host "`n添加遠程倉庫..." -ForegroundColor Yellow
    git remote add origin https://github.com/emily1977726/qa-backend.git
} else {
    Write-Host "✅ 遠程倉庫已存在: $remoteExists" -ForegroundColor Green
    Write-Host "是否要更新遠程 URL? (y/n)" -ForegroundColor Yellow
    $update = Read-Host
    if ($update -eq 'y') {
        git remote set-url origin https://github.com/emily1977726/qa-backend.git
    }
}

# 添加所有文件
Write-Host "`n添加文件到暫存區..." -ForegroundColor Yellow
git add .

# 顯示將要提交的文件
Write-Host "`n將要提交的文件:" -ForegroundColor Cyan
git status --short

# 確認提交
Write-Host "`n是否要提交並推送到 GitHub? (y/n)" -ForegroundColor Yellow
$confirm = Read-Host
if ($confirm -ne 'y') {
    Write-Host "操作已取消" -ForegroundColor Red
    exit 0
}

# 提交
Write-Host "`n提交更改..." -ForegroundColor Yellow
git commit -m "Initial commit: QA Backend API with FastAPI, Gemini AI, and Supabase"

# 設定 main 分支
Write-Host "`n設定 main 分支..." -ForegroundColor Yellow
git branch -M main

# 推送到 GitHub
Write-Host "`n推送到 GitHub..." -ForegroundColor Yellow
Write-Host "注意: 如果需要身份驗證，請使用 GitHub Personal Access Token" -ForegroundColor Cyan
git push -u origin main

if ($LASTEXITCODE -eq 0) {
    Write-Host "`n✅ 成功推送到 GitHub!" -ForegroundColor Green
    Write-Host "倉庫地址: https://github.com/emily1977726/qa-backend" -ForegroundColor Cyan
} else {
    Write-Host "`n❌ 推送失敗，請檢查錯誤訊息" -ForegroundColor Red
    Write-Host "可能需要:"
    Write-Host "1. 設置 GitHub Personal Access Token"
    Write-Host "2. 確認倉庫權限"
    Write-Host "3. 如果倉庫已存在，嘗試: git pull origin main --allow-unrelated-histories" -ForegroundColor Yellow
}
