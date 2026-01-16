# Git 設定與上傳指南

## 步驟 1: 安裝 Git（如果尚未安裝）

如果系統中沒有 Git，請先安裝：
- 下載：https://git-scm.com/download/win
- 安裝後重新啟動終端機

## 步驟 2: 執行以下命令上傳到 GitHub

打開 PowerShell 或命令提示字元，在 `d:\nan02\qa-backend` 目錄下執行：

```powershell
# 1. 初始化 Git 倉庫（如果還沒有初始化）
git init

# 2. 配置 Git 用戶資訊（如果還沒配置）
git config user.name "emily1977726"
git config user.email "your-email@example.com"

# 3. 添加所有文件到暫存區
git add .

# 4. 提交更改
git commit -m "Initial commit: QA Backend API with FastAPI, Gemini AI, and Supabase"

# 5. 添加遠程倉庫
git remote add origin https://github.com/emily1977726/qa-backend.git

# 6. 設定 main 分支為主分支
git branch -M main

# 7. 推送到 GitHub
git push -u origin main
```

## 如果遇到問題

### 如果遠程倉庫已存在
```powershell
# 先拉取遠程倉庫
git remote add origin https://github.com/emily1977726/qa-backend.git
git pull origin main --allow-unrelated-histories

# 然後推送
git push -u origin main
```

### 如果需要身份驗證
GitHub 現在需要使用 Personal Access Token 而不是密碼：
1. 前往 GitHub Settings > Developer settings > Personal access tokens > Tokens (classic)
2. 生成新的 token
3. 使用 token 作為密碼

### 如果倉庫已存在且需要強制推送（謹慎使用）
```powershell
git push -u origin main --force
```

## 已排除的文件

根據 `.gitignore`，以下文件不會被上傳：
- `.env` - 環境變數（包含敏感資訊）
- `venv/` - 虛擬環境
- `__pycache__/` - Python 緩存
- `*.pyc` - 編譯的 Python 文件

## 重要提醒

**請確保 `.env` 文件不會被上傳**，因為它包含：
- GOOGLE_API_KEY
- SUPABASE_URL
- SUPABASE_KEY

這些都是敏感資訊，不應該公開在 GitHub 上。
