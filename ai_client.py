"""AI 呼叫層：讀取 API key、組出指令、呼叫 Groq，以及提供測試用的假 AI。"""
import os

from config import MODEL, SUGGESTION_COUNT


def build_prompt(text, tone, suggestion_count=SUGGESTION_COUNT):
    """組出給 AI 的改寫指令。"""
    return (
        f"請將以下自傳或申請動機以「{tone}」的語氣改寫得更通順流暢，"
        f"並提供 {suggestion_count} 條具體的修改建議。\n"
        "請嚴格遵守回覆格式：\n"
        "1. 先寫「改寫：」接著輸出改寫後的全文（可以分段）。\n"
        "2. 全文寫完後換行，每一行以「建議：」開頭寫一條修改建議。\n"
        "3. 不要加上其他前言或結語。\n"
        "4. 不要捏造原文沒有的經歷。\n\n"
        "格式範例：\n"
        "改寫：改寫後的全文……\n"
        "建議：第一條修改建議。\n"
        "建議：第二條修改建議。\n"
        "建議：第三條修改建議。\n\n"
        "原文如下：\n"
        f"{text.strip()}"
    )


def make_groq_ask(model=MODEL):
    """建立真正呼叫 Groq API 的函式。"""
    def ask(text, tone):
        from dotenv import load_dotenv
        from groq import Groq

        load_dotenv()
        api_key = os.getenv("GROQ_API_KEY", "").strip()
        if not api_key or api_key == "paste-your-own-key-here":
            raise RuntimeError("尚未設定有效的 GROQ_API_KEY，請檢查 .env 檔案。")

        prompt = build_prompt(text, tone)
        client = Groq(api_key=api_key)
        response = client.chat.completions.create(
            model=model,
            messages=[{"role": "user", "content": prompt}],
        )
        content = response.choices[0].message.content
        if content is None:
            raise RuntimeError("AI 未回傳任何文字內容。")
        return content

    return ask


def make_fake_ask(reply=None, error=None):
    """建立測試或離線示範用的假 AI 函式，不需網路與 API key。"""
    def fake_ask(text, tone):
        if error is not None:
            raise error
        if reply is None:
            return ""
        return reply

    return fake_ask