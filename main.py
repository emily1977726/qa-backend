import os
from fastapi import FastAPI, HTTPException, Request, status
from fastapi.middleware.cors import CORSMiddleware
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from pydantic import BaseModel, Field
from google import genai  # 注意：這是 2026 新版 SDK 寫法
from supabase import create_client
from dotenv import load_dotenv

load_dotenv()

# 檢查必要的環境變數
required_env_vars = {
    "GOOGLE_API_KEY": os.getenv("GOOGLE_API_KEY"),
    "SUPABASE_URL": os.getenv("SUPABASE_URL"),
    "SUPABASE_KEY": os.getenv("SUPABASE_KEY")
}

missing_vars = [key for key, value in required_env_vars.items() if not value]
if missing_vars:
    raise ValueError(
        f"缺少必要的環境變數: {', '.join(missing_vars)}\n"
        "請確認 .env 檔案存在且包含以下變數:\n"
        "- GOOGLE_API_KEY\n"
        "- SUPABASE_URL\n"
        "- SUPABASE_KEY"
    )

app = FastAPI(
    title="QA Backend API",
    description="基於 FastAPI 的 RAG 問答系統後端",
    version="1.0.0"
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

# 自定義 422 錯誤處理器
@app.exception_handler(RequestValidationError)
async def validation_exception_handler(request: Request, exc: RequestValidationError):
    errors = exc.errors()
    error_details = []
    
    # 將錯誤訊息轉換為更友好的中文訊息
    error_messages = {
        "missing": "缺少必要欄位",
        "string_too_short": "字串長度不足（至少需要 1 個字元）",
        "string_type": "必須是字串類型",
        "value_error": "數值錯誤",
        "type_error": "類型錯誤",
        "json_invalid": "JSON 格式無效",
        "model_attributes_type": "請求體必須是有效的 JSON 對象",
        "value_error.missing": "缺少必要欄位",
        "type_error.str": "必須是字串類型"
    }
    
    for error in errors:
        error_type = error["type"]
        original_msg = error["msg"]
        
        # 根據錯誤類型提供更友好的訊息
        friendly_msg = error_messages.get(error_type, original_msg)
        
        # 特殊錯誤類型的處理
        if error_type == "string_too_short" and "min_length" in str(error):
            friendly_msg = "訊息內容不能為空，請輸入至少 1 個字元"
        elif error_type == "model_attributes_type":
            friendly_msg = "請求體格式錯誤：必須是有效的 JSON 對象，且 Content-Type 應為 'application/json'"
        elif "json" in error_type.lower() or "JSON" in str(original_msg):
            friendly_msg = "JSON 格式錯誤：請確保請求體是有效的 JSON 格式，且 Content-Type 標頭設為 'application/json'"
        
        error_details.append({
            "field": " -> ".join(str(loc) for loc in error["loc"]),
            "message": friendly_msg,
            "original_message": original_msg,
            "type": error_type
        })
    
    return JSONResponse(
        status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
        content={
            "detail": "請求驗證失敗",
            "errors": error_details,
            "help": {
                "常見問題": {
                    "Content-Type 錯誤": "請確保請求標頭包含 'Content-Type: application/json'",
                    "JSON 格式錯誤": "請確保請求體是有效的 JSON 格式，例如：{\"message\": \"您的問題\"}",
                    "缺少欄位": "請確保請求體包含 'message' 欄位",
                    "空訊息": "message 欄位不能為空，至少需要 1 個字元"
                },
                "正確的請求格式": {
                    "method": "POST",
                    "url": "/chat",
                    "headers": {
                        "Content-Type": "application/json"
                    },
                    "body": {
                        "message": "您的問題（不能為空，至少 1 個字元）"
                    }
                },
                "curl 範例": "curl -X POST \"http://localhost:8000/chat\" -H \"Content-Type: application/json\" -d '{\"message\": \"您的問題\"}'",
                "JavaScript 範例": "fetch('http://localhost:8000/chat', { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify({ message: '您的問題' }) })",
                "Python 範例": "import requests; requests.post('http://localhost:8000/chat', json={'message': '您的問題'})"
            }
        }
    )

# 初始化新版 Gemini Client
try:
    client = genai.Client(api_key=required_env_vars["GOOGLE_API_KEY"])
    supabase = create_client(
        required_env_vars["SUPABASE_URL"], 
        required_env_vars["SUPABASE_KEY"]
    )
except Exception as e:
    raise RuntimeError(f"初始化客戶端失敗: {str(e)}")

class ChatRequest(BaseModel):
    message: str = Field(..., description="用戶的問題或訊息", min_length=1)

@app.get("/")
async def root():
    return {
        "message": "QA Backend API",
        "endpoints": {
            "/chat": "POST - 發送問題並獲得回答",
            "/docs": "GET - API 文檔 (Swagger UI)",
            "/redoc": "GET - API 文檔 (ReDoc)"
        },
        "usage": {
            "method": "POST",
            "url": "/chat",
            "body": {"message": "您的問題"}
        }
    }

@app.post(
    "/chat",
    response_model=dict,
    responses={
        422: {
            "description": "驗證錯誤",
            "content": {
                "application/json": {
                    "example": {
                        "detail": "請求驗證失敗",
                        "errors": [
                            {
                                "field": "body -> message",
                                "message": "缺少必要欄位",
                                "original_message": "Field required",
                                "type": "missing"
                            }
                        ],
                        "help": {
                            "常見問題": {
                                "Content-Type 錯誤": "請確保請求標頭包含 'Content-Type: application/json'",
                                "JSON 格式錯誤": "請確保請求體是有效的 JSON 格式",
                                "缺少欄位": "請確保請求體包含 'message' 欄位",
                                "空訊息": "message 欄位不能為空，至少需要 1 個字元"
                            }
                        }
                    }
                }
            }
        }
    }
)
async def chat(request: ChatRequest):
    user_query = request.message
    print(f"\n[收到提問] {user_query}")

    try:
        # 1. 產生向量 (新版語法)
        print("1. 正在產生向量...")
        emb_res = client.models.embed_content(
            model="text-embedding-004",
            contents=user_query
        )
        query_vector = emb_res.embeddings[0].values
        print("   [OK] 向量產生成功")

        # 2. 檢索 Supabase
        print("2. 正在檢索資料庫...")
        documents = []
        try:
            rpc_res = supabase.rpc("match_documents", {
                "query_embedding": query_vector,
                "match_threshold": 0.3, # 降低門檻測試
                "match_count": 3
            }).execute()
            
            documents = rpc_res.data if rpc_res and hasattr(rpc_res, 'data') and rpc_res.data else []
            print(f"   [OK] 檢索完成，找到 {len(documents)} 筆參考資料")
        except Exception as rpc_error:
            print(f"   [警告] Supabase RPC 錯誤: {rpc_error}")
            print("   使用備用檢索方法...")
            # 備用方法：直接查詢 documents 表
            try:
                docs_res = supabase.table("documents").select("*").limit(3).execute()
                documents = docs_res.data if docs_res and hasattr(docs_res, 'data') and docs_res.data else []
                print(f"   [OK] 備用檢索完成，找到 {len(documents)} 筆參考資料")
            except Exception as backup_error:
                print(f"   [警告] 備用檢索也失敗: {backup_error}")
                documents = []  # 確保 documents 是一個列表

        # 3. 呼叫 Gemini 生成答案
        print("3. 正在生成回答...")
        context = "\n".join([d['content'] for d in documents]) if documents else "無參考資料"
        
        prompt = f"請根據資料回答問題：\n資料：{context}\n問題：{user_query}"
        
        # 嘗試多個模型作為備選（如果某個模型配額用盡，嘗試下一個）
        # 注意：根據您的 API 配置，可能需要調整模型名稱
        models_to_try = [
            "gemini-pro",  # 最基礎的模型
            "gemini-1.5-flash",
            "gemini-1.5-pro"
        ]
        
        response = None
        last_error = None
        
        for model_name in models_to_try:
            try:
                print(f"   嘗試使用模型: {model_name}")
                response = client.models.generate_content(
                    model=model_name,
                    contents=prompt
                )
                print(f"   [OK] 使用 {model_name} 生成成功")
                break
            except Exception as model_error:
                last_error = model_error
                error_str = str(model_error)
                print(f"   [錯誤] {model_name} 失敗: {error_str[:200]}")
                if "429" in error_str or "RESOURCE_EXHAUSTED" in error_str or "quota" in error_str.lower() or "404" in error_str:
                    print(f"   [警告] {model_name} 不可用，嘗試下一個模型...")
                    continue
                else:
                    # 其他錯誤也嘗試下一個模型
                    print(f"   [警告] {model_name} 發生錯誤，嘗試下一個模型...")
                    continue
        
        if response is None:
            # 如果所有模型都無法使用，返回備用回答
            print("   [警告] 所有模型都無法使用，使用備用回答")
            try:
                if documents and len(documents) > 0:
                    # 如果有參考資料，返回第一個最相關的答案
                    first_doc = documents[0] if isinstance(documents, list) else documents
                    content = first_doc.get('content', '無相關資料') if isinstance(first_doc, dict) else str(first_doc)
                    answer_text = f"根據資料庫資料，我找到以下相關資訊：\n\n{content}"
                else:
                    answer_text = "抱歉，目前無法生成回答。請檢查 API 配置或稍後再試。所有模型都無法使用。"
            except Exception as fallback_error:
                print(f"   [錯誤] 備用回答生成失敗: {fallback_error}")
                answer_text = "抱歉，目前無法生成回答。請檢查 API 配置或稍後再試。"
            return {"answer": answer_text, "sources": documents if documents else [], "note": "使用了備用回答機制"}
        
        print("   [OK] 回答生成成功")
        # 確保正確取得回應文字
        answer_text = None
        try:
            # 方法 1: 直接使用 text 屬性
            if hasattr(response, 'text') and callable(getattr(response, 'text', None)):
                try:
                    answer_text = response.text()
                except:
                    pass
            elif hasattr(response, 'text') and response.text:
                answer_text = response.text
            
            # 方法 2: 從 candidates 中提取文字
            if not answer_text and hasattr(response, 'candidates') and response.candidates:
                text_parts = []
                for candidate in response.candidates:
                    if hasattr(candidate, 'content') and candidate.content:
                        if hasattr(candidate.content, 'parts') and candidate.content.parts:
                            for part in candidate.content.parts:
                                # 檢查是否有 text 屬性
                                if hasattr(part, 'text'):
                                    part_text = part.text
                                    if part_text:
                                        text_parts.append(str(part_text))
                if text_parts:
                    answer_text = ''.join(text_parts)
            
            # 方法 3: 嘗試使用 parse 方法
            if not answer_text and hasattr(response, 'parse'):
                try:
                    parsed = response.parse()
                    if isinstance(parsed, str):
                        answer_text = parsed
                    elif hasattr(parsed, 'text'):
                        answer_text = parsed.text
                except:
                    pass
            
            # 驗證和清理回應文字
            if answer_text:
                answer_text = str(answer_text).strip()
                # 移除可能的編碼問題
                answer_text = answer_text.replace('\u200b', '').replace('\ufeff', '')
            
            # 如果仍然沒有有效的回應文字
            if not answer_text or len(answer_text) == 0:
                print("   [警告] 無法提取回應文字，使用備用回答")
                if documents and len(documents) > 0:
                    first_doc = documents[0] if isinstance(documents, list) else documents
                    content = first_doc.get('content', '無相關資料') if isinstance(first_doc, dict) else str(first_doc)
                    answer_text = f"根據資料庫資料，我找到以下相關資訊：\n\n{content}"
                else:
                    answer_text = "抱歉，無法生成回答。請檢查 API 配置或稍後再試。"
                    
        except Exception as extract_error:
            print(f"   [錯誤] 提取回應文字時發生錯誤: {extract_error}")
            print(f"   回應類型: {type(response)}")
            print(f"   回應屬性: {dir(response)}")
            # 使用備用回答
            if documents and len(documents) > 0:
                try:
                    first_doc = documents[0] if isinstance(documents, list) else documents
                    content = first_doc.get('content', '無相關資料') if isinstance(first_doc, dict) else str(first_doc)
                    answer_text = f"根據資料庫資料，我找到以下相關資訊：\n\n{content}"
                except:
                    answer_text = "抱歉，無法生成回答。請檢查 API 配置或稍後再試。"
            else:
                answer_text = "抱歉，無法生成回答。請檢查 API 配置或稍後再試。"
        
        return {"answer": answer_text, "sources": documents}
#------------------------------------------------------
    except Exception as e:
        # 關鍵：將詳細錯誤印在 Terminal 裡
        error_type = type(e).__name__
        error_msg = str(e)
        print(f"[錯誤] 出錯了！錯誤類型: {error_type}")
        print(f"[錯誤] 錯誤訊息: {error_msg}")
        
        # 針對配額錯誤提供更友好的訊息
        if "429" in error_msg or "RESOURCE_EXHAUSTED" in error_msg or "quota" in error_msg.lower():
            user_friendly_msg = "API 配額已用盡，請稍後再試或檢查您的 API 配額設定。"
        else:
            user_friendly_msg = error_msg
        
        raise HTTPException(status_code=500, detail=user_friendly_msg)

if __name__ == "__main__":
    import uvicorn
    import socket
    import sys
    
    # 預設端口
    DEFAULT_PORT = 8000
    
    def check_port(port):
        """檢查端口是否可用"""
        with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
            try:
                s.bind(('0.0.0.0', port))
                return True
            except OSError:
                return False
    
    # 從環境變數獲取端口，如果沒有則使用預設值
    port = int(os.getenv("PORT", DEFAULT_PORT))
    
    # 檢查端口是否被佔用
    if not check_port(port):
        print(f"⚠️  警告：端口 {port} 已被佔用，嘗試使用其他端口...")
        # 嘗試找到可用端口
        for alternative_port in range(port + 1, port + 10):
            if check_port(alternative_port):
                port = alternative_port
                print(f"✅ 使用端口 {port} 啟動服務")
                break
        else:
            print(f"❌ 錯誤：無法找到可用端口（嘗試範圍：{port} - {port + 9}）")
            print(f"請檢查是否有其他服務佔用了端口，或手動設定 PORT 環境變數")
            sys.exit(1)
    
    print(f"🚀 啟動 FastAPI 服務...")
    print(f"📍 服務地址: http://0.0.0.0:{port}")
    print(f"📍 本地訪問: http://localhost:{port}")
    print(f"📍 API 文檔: http://localhost:{port}/docs")
    print(f"")
    
    try:
        uvicorn.run(app, host="0.0.0.0", port=port, log_level="info")
    except OSError as e:
        if "Address already in use" in str(e) or "只允許使用一次" in str(e):
            print(f"❌ 錯誤：端口 {port} 已被佔用")
            print(f"請執行以下命令檢查並關閉佔用端口的進程：")
            print(f"   Windows: netstat -ano | findstr :{port}")
            print(f"   然後使用 taskkill /PID <PID> /F 關閉進程")
            sys.exit(1)
        else:
            raise