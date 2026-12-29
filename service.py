"""應用邏輯層：輸入檢查、字數計算、解析 AI 回覆與產生畫面訊息。"""
import re

from config import MAX_CHARS, MIN_CHARS, SUGGESTION_COUNT, TONES

_REWRITE_MARKER = re.compile(r"(?:\*\*改寫\s*[:：]\*\*|改寫\s*[:：])")
_SUGGESTION_LINE = re.compile(
    r"^(?:[-*•]\s*|\d+[.)、]\s*)?(?P<bold>\*\*)?建議\s*[:：]\s*(?:\*\*)?\s*(?P<text>.*)$"
)


def _result(ok, message, rewritten="", suggestions=None, original_length=0, rewritten_length=0):
    return {
        "ok": ok,
        "message": message,
        "rewritten": rewritten,
        "suggestions": list(suggestions) if suggestions is not None else [],
        "original_length": original_length,
        "rewritten_length": rewritten_length,
    }


def count_chars(text):
    """計算字數，不包含空白與換行。"""
    if not isinstance(text, str):
        return 0
    return len(re.sub(r"\s+", "", text))


def parse_reply(reply):
    """將 AI 回覆解析為 (改寫全文, 建議清單)；找不到「改寫：」或內容空白回傳 (None, [])。"""
    if not isinstance(reply, str):
        return None, []

    match = _REWRITE_MARKER.search(reply)
    if not match:
        return None, []

    after_marker = reply[match.end():]
    rewritten_lines = []
    suggestions = []
    in_suggestions = False

    for raw_line in after_marker.splitlines():
        stripped = raw_line.strip()
        if not stripped:
            if not in_suggestions and rewritten_lines:
                rewritten_lines.append("")
            continue

        suggestion_match = _SUGGESTION_LINE.match(stripped)
        if suggestion_match:
            in_suggestions = True
            content = suggestion_match.group("text").strip()
            if suggestion_match.group("bold"):
                content = re.sub(r"\s*\*\*$", "", content).strip()
            if content:
                suggestions.append(content)
        elif not in_suggestions:
            rewritten_lines.append(stripped)

    rewritten = "\n".join(rewritten_lines).strip()
    if not rewritten:
        return None, []

    return rewritten, suggestions[:SUGGESTION_COUNT]


def rewrite_bio(text, tone, ask_fn):
    """主流程：檢查輸入 → 呼叫 AI → 解析回覆 → 產生結果與訊息。"""
    if not isinstance(text, str):
        return _result(False, "請先貼上自傳內容。")

    orig_len = count_chars(text)
    if orig_len == 0:
        return _result(False, "請先貼上自傳內容。")
    if orig_len < MIN_CHARS:
        return _result(False, f"內容太短，請至少寫 {MIN_CHARS} 字。")
    if orig_len > MAX_CHARS:
        return _result(False, f"內容太長，請在 {MAX_CHARS} 字以內。")
    if tone not in TONES:
        return _result(False, "請選擇語氣。")

    try:
        reply = ask_fn(text, tone)
    except Exception:
        return _result(False, "AI 暫時無法回應，請稍後再試。")

    if not isinstance(reply, str):
        return _result(False, "AI 暫時無法回應，請稍後再試。")

    rewritten, suggestions = parse_reply(reply)
    if rewritten is None:
        return _result(False, "AI 回覆格式不正確，請再試一次。")

    new_len = count_chars(rewritten)
    if new_len > orig_len * 1.5:
        message = f"改寫完成，共 {new_len} 字。改寫後比原文長很多，請確認內容。"
    else:
        message = f"改寫完成，共 {new_len} 字。"
    message += "送出前請再自己讀一遍。"

    return _result(
        True,
        message,
        rewritten=rewritten,
        suggestions=suggestions,
        original_length=orig_len,
        rewritten_length=new_len,
    )


def format_suggestions(suggestions):
    """將建議清單格式化成畫面顯示文字。"""
    if not suggestions:
        return ""
    return "\n".join(f"{idx}. {item}" for idx, item in enumerate(suggestions, start=1))