import service
from ai_client import make_fake_ask

VALID_REPLY = (
    "改寫：" + "我" * 60 + "\n"
    "建議：補充具體數據。\n"
    "建議：精簡重複用詞。\n"
    "建議：加強結尾動機。"
)

LONG_REPLY = "改寫：" + "我" * 91 + "\n建議：內容偏長請精簡。"


def test_rewrite_bio_success():
    res = service.rewrite_bio("我" * 60, "正式", make_fake_ask(VALID_REPLY))
    assert res["ok"] is True
    assert res["message"] == "改寫完成，共 60 字。送出前請再自己讀一遍。"
    assert res["original_length"] == 60
    # 故意寫錯：實際為 60，先寫 999 讓 CI 亮紅燈
    assert res["rewritten_length"] == 999
    assert len(res["suggestions"]) == 3


def test_rewrite_bio_too_long_warning():
    res = service.rewrite_bio("我" * 60, "親切", make_fake_ask(LONG_REPLY))
    assert res["ok"] is True
    assert res["message"] == "改寫完成，共 91 字。改寫後比原文長很多，請確認內容。送出前請再自己讀一遍。"
    assert len(res["suggestions"]) == 1


def test_count_chars_ignores_whitespace():
    assert service.count_chars("甲 乙\n丙\t丁") == 4