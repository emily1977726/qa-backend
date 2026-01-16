import os
import pandas as pd
import google.genai as genai
from supabase import create_client
from dotenv import load_dotenv

# 1. 載入環境變數
load_dotenv()

# 2. 初始化 Gemini 與 Supabase 連線
client = genai.Client(api_key=os.getenv("GOOGLE_API_KEY"))
supabase = create_client(
    os.getenv("SUPABASE_URL"), 
    os.getenv("SUPABASE_KEY")
)

def ingest_data(file_path, skip_existing=True):
    """
    將 CSV 文件中的問答資料匯入 Supabase
    
    Args:
        file_path: CSV 文件路徑
        skip_existing: 是否跳過已存在的資料（根據 metadata.no 判斷）
    """
    # 讀取 CSV
    try:
        df = pd.read_csv(file_path)
    except Exception as e:
        print(f"❌ 讀取 CSV 失敗: {e}")
        return

    print(f"🚀 開始處理 {len(df)} 筆語料...")
    
    # 如果啟用跳過已存在資料，先查詢已存在的編號
    existing_nos = set()
    if skip_existing:
        try:
            print("📋 檢查已存在的資料...")
            existing_data = supabase.table("documents").select("metadata").execute()
            if existing_data.data:
                for item in existing_data.data:
                    if item.get("metadata") and "no" in item["metadata"]:
                        existing_nos.add(int(item["metadata"]["no"]))
                print(f"   發現 {len(existing_nos)} 筆已存在的資料，將跳過")
        except Exception as e:
            print(f"   ⚠️ 檢查已存在資料時發生錯誤: {e}，將繼續處理所有資料")
    
    success_count = 0
    skip_count = 0
    error_count = 0
    
#---------------------------------------------------
# 將資料存入 Supabase
#---------------------------------------------------
    for index, row in df.iterrows():
        # 1. 取得 CSV 欄位內容
        no = int(row['no'])
        question = row['question']
        answer = row['answer']

        # 檢查是否已存在
        if skip_existing and no in existing_nos:
            print(f"⏭️  跳過第 {no} 筆資料（已存在）")
            skip_count += 1
            continue

        # 2. 組合要存入資料庫的完整內容 (讓 AI 有完整的 Q&A 背景資訊)
        full_content = f"問題：{question}\n回答：{answer}"

        try:
            # 3. 產生向量 (建議針對 'question' 產生向量，這樣搜尋時最精準)
            result = client.models.embed_content(
                model="text-embedding-004",
                contents=question  # 使用問題來計算向量
            )
            embedding = result.embeddings[0].values

            # 4. 準備存入 Supabase 的資料
            data = {
                "content": full_content,  # 存入組合後的 Q&A
                "embedding": embedding,
                "metadata": {
                    "no": no,        # 存入編號
                    "source": file_path
                }
            }
            
            # 5. 插入資料（使用 upsert 避免重複）
            supabase.table("documents").insert(data).execute()
            success_count += 1
            print(f"✅ 已完成第 {no} 筆資料 ({success_count}/{len(df)})")

        except Exception as e:
            error_count += 1
            error_msg = str(e)
            # 檢查是否為重複資料錯誤
            if "duplicate" in error_msg.lower() or "unique" in error_msg.lower():
                print(f"⚠️  第 {no} 筆資料已存在，跳過")
                skip_count += 1
            else:
                print(f"❌ 第 {no} 筆處理失敗: {error_msg[:100]}")

    print(f"\n✨ 處理完成！")
    print(f"   ✅ 成功: {success_count} 筆")
    print(f"   ⏭️  跳過: {skip_count} 筆")
    print(f"   ❌ 失敗: {error_count} 筆")
    print(f"   📊 總計: {len(df)} 筆")

if __name__ == "__main__":
    # 請確保檔案名稱與路徑正確
    ingest_data("QA.csv")