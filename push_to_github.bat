@echo off
chcp 65001 >nul
setlocal enabledelayedexpansion
echo.
echo ============================================
echo GitHub 推送腳本
echo ============================================
echo.

REM 檢查 Git 是否可用
where git >nul 2>&1
if %errorlevel% neq 0 (
    echo [錯誤] Git 未找到，請確認 Git 已安裝並在 PATH 中
    echo 下載 Git: https://git-scm.com/download/win
    pause
    exit /b 1
)

echo [步驟 1] 初始化 Git 倉庫...
if not exist .git (
    git init
) else (
    echo Git 倉庫已存在
)

echo.
echo [步驟 2] 檢查遠程倉庫...
git remote get-url origin >nul 2>&1
if %errorlevel% neq 0 (
    echo 添加遠程倉庫...
    git remote add origin https://github.com/emily1977726/qa-backend.git
) else (
    echo 遠程倉庫已存在，更新 URL...
    git remote set-url origin https://github.com/emily1977726/qa-backend.git
)

echo.
echo [步驟 3] 添加文件到暫存區...
git add .

echo.
echo [步驟 4] 將要提交的文件:
git status --short

echo.
echo [步驟 5] 提交更改...
git commit -m "Initial commit: QA Backend API with FastAPI, Gemini AI, and Supabase"

echo.
echo [步驟 6] 設定 main 分支...
git branch -M main

echo.
echo [步驟 7] 檢查遠程倉庫狀態...
git ls-remote origin >nul 2>&1
if %errorlevel% equ 0 (
    echo 遠程倉庫已存在，先拉取遠程代碼...
    git fetch origin main
    if exist .git\MERGE_HEAD (
        echo 檢測到未完成的合併，正在取消...
        git merge --abort 2>nul
    )
    git pull origin main --allow-unrelated-histories --no-rebase
    if %errorlevel% neq 0 (
        echo 拉取失敗，使用強制推送模式（請確認是否覆蓋遠程代碼）
        echo.
        set /p FORCE_PUSH="是否要強制推送（將覆蓋遠程代碼）? (y/n): "
        if /i "!FORCE_PUSH!"=="y" (
            git push -u origin main --force
        ) else (
            echo 已取消推送，請手動解決衝突後再推送
            pause
            exit /b 1
        )
    ) else (
        echo 成功拉取遠程代碼，現在推送...
        git push -u origin main
    )
) else (
    echo 遠程倉庫為空，直接推送...
    git push -u origin main
)

if %errorlevel% equ 0 (
    echo.
    echo ============================================
    echo 成功推送到 GitHub!
    echo 倉庫地址: https://github.com/emily1977726/qa-backend
    echo ============================================
) else (
    echo.
    echo ============================================
    echo 推送失敗，請檢查以下事項:
    echo 1. GitHub Personal Access Token 是否正確
    echo 2. 倉庫權限是否足夠
    echo 3. 網路連線是否正常
    echo.
    echo 如果需要強制推送，請手動執行:
    echo    git push -u origin main --force
    echo ============================================
)

echo.
pause
