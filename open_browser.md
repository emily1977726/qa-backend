# 🚀 QA Backend API

FastAPI 伺服器運行在 **http://localhost:8000**

## 快速連結

點擊以下連結在 Cursor 內建瀏覽器中打開：

- [📚 Swagger UI 文檔](http://localhost:8000/docs) - 互動式 API 測試介面（推薦）
- [🏠 API 根端點](http://localhost:8000) - API 基本資訊
- [📖 ReDoc 文檔](http://localhost:8000/redoc) - 另一種 API 文檔格式

## 測試 API

### 使用 Swagger UI（推薦）

1. 打開 [Swagger UI](http://localhost:8000/docs)
2. 找到 `/chat` 端點
3. 點擊 "Try it out"
4. 輸入 JSON：
```json
{
  "message": "醫美跟一般美容有什麼差別？"
}
```
5. 點擊 "Execute" 執行

### 使用 curl

```bash
curl -X POST "http://localhost:8000/chat" \
  -H "Content-Type: application/json" \
  -d '{"message": "醫美跟一般美容有什麼差別？"}'
```

## API 端點說明

- **GET /** - 返回 API 基本資訊
- **POST /chat** - 發送問題並獲得 AI 回答
- **GET /docs** - Swagger UI 互動式文檔
- **GET /redoc** - ReDoc API 文檔
