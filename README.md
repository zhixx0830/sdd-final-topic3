# AI 自傳修飾小幫手

貼上一段自傳或申請動機（50–800 字）並選擇語氣，系統會透過 Groq API（`openai/gpt-oss-20b`）改寫成更通順的版本，並提供最多 3 條修改建議。

## 執行方式

1. 安裝套件：
   ```powershell
   pip install -r requirements.txt

## 系統架構

本專案依職責分層，各檔案負責項目如下：

| 檔案 | 職責 | 說明 |
| --- | --- | --- |
| `config.py` | 設定 | 存放語氣清單、字數上下限、建議條數與模型名稱，不含任何邏輯 |
| `ai_client.py` | AI 呼叫 | 讀取 `.env` 中的 API key、組出給 AI 的指令、呼叫 Groq API，並提供測試用的假 AI |
| `service.py` | 應用邏輯 | 負責輸入檢查、字數計算、解析 AI 回覆與產生畫面訊息（不匯入 `groq`、`gradio`） |
| `app.py` | 介面 | 提供 Gradio 網頁畫面，不直接呼叫 Groq，也不寫輸入檢查規則 |
| `.env.example` | 環境範本 | 記錄 `GROQ_API_KEY` 設定範例（不含真實金鑰） |
| `.gitignore` | Git 排除設定 | 排除 `.env` 與暫存檔，避免金鑰外洩 |
| `requirements.txt` | 套件清單 | 列出專案所需 Python 套件 |
| `pytest.ini` | 測試設定 | 設定 pytest 模組搜尋路徑 |