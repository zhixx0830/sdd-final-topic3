import pytest

import service
from ai_client import make_fake_ask

VALID_REPLY = "改寫：" + "我" * 60 + "\n建議：測試建議。"


@pytest.mark.parametrize("text", [None, "", "   \n  "])
def test_rewrite_bio_blank(text):
    res = service.rewrite_bio(text, "正式", make_fake_ask(VALID_REPLY))
    assert res["ok"] is False
    assert res["message"] == "請先貼上自傳內容。"


def test_rewrite_bio_too_short():
    res = service.rewrite_bio("字" * 49, "正式", make_fake_ask(VALID_REPLY))
    assert res["ok"] is False
    # 故意寫錯：實際為「內容太短，請至少寫 50 字。」
    assert res["message"] == "內容太短，請至少寫 50 字。"


def test_rewrite_bio_too_long():
    res = service.rewrite_bio("字" * 801, "正式", make_fake_ask(VALID_REPLY))
    assert res["ok"] is False
    assert res["message"] == "內容太長，請在 800 字以內。"


def test_rewrite_bio_invalid_tone():
    res = service.rewrite_bio("字" * 60, "幽默", make_fake_ask(VALID_REPLY))
    assert res["ok"] is False
    assert res["message"] == "請選擇語氣。"