"""產生 GitHub Pages 靜態示範網頁（輸出至 _site/index.html）。"""
import html
import json
import os
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from config import APP_TITLE, MAX_CHARS, MIN_CHARS, MODEL, SUGGESTION_COUNT, TONES


def build_html(version: str) -> str:
    title_esc = html.escape(APP_TITLE)
    model_esc = html.escape(MODEL)
    version_esc = html.escape(version)
    tones_options = "\n".join(
        f'          <option value="{html.escape(t)}">{html.escape(t)}</option>'
        for t in TONES
    )
    tones_json = json.dumps(TONES, ensure_ascii=False).replace("</", "<\\/")

    return f"""<!DOCTYPE html>
<html lang="zh-Hant">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>{title_esc}</title>
  <style>
    * {{ box-sizing: border-box; }}
    body {{
      margin: 0;
      font-family: "Noto Sans TC", "Microsoft JhengHei", sans-serif;
      background: #f5f7fb;
      color: #1e293b;
      line-height: 1.6;
    }}
    .container {{
      max-width: 780px;
      margin: 32px auto;
      padding: 28px;
      background: #ffffff;
      border-radius: 12px;
      box-shadow: 0 4px 16px rgba(15, 23, 42, 0.08);
    }}
    h1 {{ margin: 0 0 8px; font-size: 1.75rem; }}
    .desc {{ margin: 0 0 20px; color: #475569; font-size: 0.95rem; }}
    .badge {{
      display: inline-block;
      background: #e0f2fe;
      color: #0369a1;
      padding: 2px 10px;
      border-radius: 999px;
      font-size: 0.8rem;
      margin-bottom: 12px;
    }}
    label {{ display: block; font-weight: 600; margin: 14px 0 6px; }}
    textarea, select {{
      width: 100%;
      padding: 10px 12px;
      border: 1px solid #cbd5e1;
      border-radius: 8px;
      font-size: 0.95rem;
      font-family: inherit;
    }}
    textarea {{ min-height: 130px; resize: vertical; }}
    .row {{ display: flex; justify-content: space-between; align-items: center; margin-top: 4px; }}
    .counter {{ font-size: 0.85rem; color: #64748b; }}
    button {{
      margin-top: 16px;
      width: 100%;
      padding: 12px;
      background: #2563eb;
      color: #fff;
      border: none;
      border-radius: 8px;
      font-size: 1rem;
      font-weight: 600;
      cursor: pointer;
    }}
    button:hover {{ background: #1d4ed8; }}
    .btn-demo {{
      margin-top: 8px;
      padding: 6px 12px;
      width: auto;
      background: #f1f5f9;
      color: #334155;
      border: 1px solid #cbd5e1;
      font-size: 0.85rem;
      font-weight: 500;
    }}
    .btn-demo:hover {{ background: #e2e8f0; }}
    .status {{
      margin-top: 14px;
      padding: 10px 12px;
      border-radius: 8px;
      background: #f1f5f9;
      min-height: 44px;
      font-weight: 500;
    }}
    .status.ok {{ background: #dcfce7; color: #166534; }}
    .status.err {{ background: #fee2e2; color: #991b1b; }}
    .output {{
      white-space: pre-wrap;
      background: #f8fafc;
      border: 1px solid #e2e8f0;
      border-radius: 8px;
      padding: 12px;
      min-height: 80px;
    }}
    footer {{
      margin-top: 22px;
      padding-top: 12px;
      border-top: 1px solid #e2e8f0;
      font-size: 0.82rem;
      color: #64748b;
    }}
  </style>
</head>
<body>
  <main class="container">
    <span class="badge">GitHub Pages 靜態示範版（離線模擬 AI）</span>
    <h1>{title_esc}</h1>
    <p class="desc">請貼上 {MIN_CHARS}–{MAX_CHARS} 字的自傳或申請動機，選擇語氣後點擊「開始修飾」，即可獲得改寫結果與最多 {SUGGESTION_COUNT} 條修改建議。</p>

    <label for="bio-input">自傳或申請動機原文（{MIN_CHARS}–{MAX_CHARS} 字）</label>
    <textarea id="bio-input" placeholder="請貼上自傳或申請動機……"></textarea>
    <div class="row">
      <button type="button" class="btn-demo" id="fill-demo">填入範例自傳</button>
      <span class="counter" id="char-count">目前字數：0 字（不含空白與換行）</span>
    </div>

    <label for="tone-select">語氣</label>
    <select id="tone-select">
{tones_options}
    </select>

    <button type="button" id="submit-btn">開始修飾</button>

    <label>訊息</label>
    <div class="status" id="status-output">尚未執行</div>

    <label>改寫結果</label>
    <div class="output" id="rewritten-output"></div>

    <label>修改建議</label>
    <div class="output" id="suggestions-output"></div>

    <footer>
      模型設定：<code>{model_esc}</code> ｜ 部署版本：<code>{version_esc}</code><br />
      本頁由 GitHub Actions 自動建置並部署；靜態網頁不內嵌 API key，按下修飾後以內建模擬回覆展示系統規格。
    </footer>
  </main>

  <script>
    const MIN_CHARS = {MIN_CHARS};
    const MAX_CHARS = {MAX_CHARS};
    const SUGGESTION_COUNT = {SUGGESTION_COUNT};
    const TONES = {tones_json};

    const DEMO_BIO = "我是一位就讀資訊相關科系的學生，在校期間參與多次專題開發，負責後端邏輯與自動化測試流程。面對問題時，我習慣先釐清需求並與組員充分溝通，希望能將所學應用於實務環境中，持續精進技術能力。";

    const bioInput = document.getElementById("bio-input");
    const toneSelect = document.getElementById("tone-select");
    const charCount = document.getElementById("char-count");
    const statusOut = document.getElementById("status-output");
    const rewrittenOut = document.getElementById("rewritten-output");
    const suggestionsOut = document.getElementById("suggestions-output");

    function countChars(text) {{
      return text.replace(/\\s+/g, "").length;
    }}

    function updateCounter() {{
      charCount.textContent = "目前字數：" + countChars(bioInput.value) + " 字（不含空白與換行）";
    }}

    bioInput.addEventListener("input", updateCounter);
    document.getElementById("fill-demo").addEventListener("click", function () {{
      bioInput.value = DEMO_BIO;
      updateCounter();
    }});

    document.getElementById("submit-btn").addEventListener("click", function () {{
      const text = bioInput.value;
      const tone = toneSelect.value;
      const origLen = countChars(text);

      rewrittenOut.textContent = "";
      suggestionsOut.textContent = "";
      statusOut.className = "status err";

      if (origLen === 0) {{
        statusOut.textContent = "請先貼上自傳內容。";
        return;
      }}
      if (origLen < MIN_CHARS) {{
        statusOut.textContent = "內容太短，請至少寫 " + MIN_CHARS + " 字。";
        return;
      }}
      if (origLen > MAX_CHARS) {{
        statusOut.textContent = "內容太長，請在 " + MAX_CHARS + " 字以內。";
        return;
      }}
      if (!TONES.includes(tone)) {{
        statusOut.textContent = "請選擇語氣。";
        return;
      }}

      const rewritten =
        "【" + tone + "語氣示範改寫】\\n" +
        text.trim() +
        "\\n\\n期待未來能在團隊中持續精進並發揮所學。";

      const suggestions = [
        "可補充一項具體的專題成果或量化數據，提升說服力。",
        "首段可更明確點出申請動機與目標方向。",
        "結尾語氣已調整為「" + tone + "」，建議保留重點並精簡重複字詞。",
      ].slice(0, SUGGESTION_COUNT);

      const newLen = countChars(rewritten);
      let msg = "改寫完成，共 " + newLen + " 字。";
      if (newLen > origLen * 1.5) {{
        msg += "改寫後比原文長很多，請確認內容。";
      }}
      msg += "送出前請再自己讀一遍。";

      statusOut.className = "status ok";
      statusOut.textContent = msg;
      rewrittenOut.textContent = rewritten;
      suggestionsOut.textContent = suggestions.map(function (s, i) {{ return (i + 1) + ". " + s; }}).join("\\n");
    }});
  </script>
</body>
</html>
"""


def main() -> None:
    out_dir = ROOT / "_site"
    out_dir.mkdir(parents=True, exist_ok=True)
    version = os.getenv("GITHUB_SHA", "local")[:7]
    (out_dir / "index.html").write_text(build_html(version), encoding="utf-8")
    print(f"已產生 _site/index.html，版本 {version}")


if __name__ == "__main__":
    main()