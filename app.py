"""介面層：Gradio 網頁介面（支援 --fake 離線示範）。"""
import sys

import gradio as gr

import ai_client
import service
from config import APP_TITLE, MAX_CHARS, MIN_CHARS, TONES

FAKE_REPLY = (
    "改寫：我是一位對資訊科技充滿熱忱的學生，在大學期間透過專題合作累積了程式開發與團隊溝通經驗。"
    "面對問題時，我習慣先拆解需求並主動尋找解決方案。\n\n"
    "未來希望能將所學應用於實務環境中，持續精進技術能力並為團隊帶來穩定貢獻。\n"
    "建議：可補充一項具體的專題成果或量化數據，提升說服力。\n"
    "建議：首段可更明確點出申請目標或動機。\n"
    "建議：結尾語氣自然，建議保留並精簡重複字詞。"
)


def get_ask():
    if "--fake" in sys.argv:
        return ai_client.make_fake_ask(FAKE_REPLY)
    return ai_client.make_groq_ask()


def build_demo(ask_fn=None):
    active_ask_fn = ask_fn if ask_fn is not None else get_ask()

    def on_click(text, tone):
        res = service.rewrite_bio(text, tone, active_ask_fn)
        return res["message"], res["rewritten"], service.format_suggestions(res["suggestions"])

    with gr.Blocks(title=APP_TITLE) as demo:
        gr.Markdown(f"# {APP_TITLE}")
        gr.Markdown("請貼上 50–800 字的自傳或申請動機，選擇語氣後點擊「開始修飾」，即可獲得改寫結果與最多 3 條修改建議。")
        bio_input = gr.Textbox(
            label=f"自傳或申請動機原文（{MIN_CHARS}–{MAX_CHARS} 字）",
            placeholder="請貼上自傳或申請動機……",
            lines=8,
        )
        tone_dropdown = gr.Dropdown(
            choices=TONES,
            value=TONES[0],
            label="語氣",
        )
        submit_btn = gr.Button("開始修飾", variant="primary")
        status_output = gr.Textbox(label="訊息", interactive=False)
        rewritten_output = gr.Textbox(label="改寫結果", lines=8, interactive=False)
        suggestions_output = gr.Textbox(label="修改建議", lines=5, interactive=False)

        submit_btn.click(
            fn=on_click,
            inputs=[bio_input, tone_dropdown],
            outputs=[status_output, rewritten_output, suggestions_output],
        )

    return demo


if __name__ == "__main__":
    build_demo().launch()