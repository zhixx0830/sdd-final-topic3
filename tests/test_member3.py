import service
from ai_client import build_prompt, make_fake_ask

FOUR_SUGGESTIONS_REPLY = (
    "改寫：" + "測" * 60 + "\n"
    "建議：建議一\n"
    "建議：建議二\n"
    "建議：建議三\n"
    "建議：建議四"
)


def test_rewrite_bio_ai_error():
    fake_ask = make_fake_ask(error=RuntimeError("連線逾時"))
    res = service.rewrite_bio("我" * 60, "正式", fake_ask)
    assert res["ok"] is False
    assert res["message"] == "AI 暫時無法回應，請稍後再試。"


def test_rewrite_bio_invalid_format():
    res = service.rewrite_bio("我" * 60, "正式", make_fake_ask("這段回覆沒有標記"))
    assert res["ok"] is False
    assert res["message"] == "AI 回覆格式不正確，請再試一次。"


def test_rewrite_bio_caps_suggestions_at_three():
    res = service.rewrite_bio("我" * 60, "簡潔", make_fake_ask(FOUR_SUGGESTIONS_REPLY))
    assert res["ok"] is True
    # 故意寫錯：實際最多只取前 3 條，先寫 4 讓 CI 亮紅燈
    assert len(res["suggestions"]) == 4


def test_build_prompt_contains_constraints():
    prompt = build_prompt("我" * 60, "自信")
    assert "自信" in prompt
    assert "不要捏造原文沒有的經歷" in prompt
    assert "3 條" in prompt