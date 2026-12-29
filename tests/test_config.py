from config import APP_TITLE, MAX_CHARS, MIN_CHARS, MODEL, SUGGESTION_COUNT, TONES


def test_config_values():
    assert APP_TITLE == "AI 自傳修飾小幫手"
    assert MIN_CHARS == 50
    assert MAX_CHARS == 800
    assert SUGGESTION_COUNT == 3
    assert MODEL == "openai/gpt-oss-20b"


def test_tones_complete():
    for tone in ["正式", "親切", "簡潔", "熱情", "謙虛", "自信"]:
        assert tone in TONES