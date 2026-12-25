import logging

import gradio as gr

from sahaya import speech, vision
from sahaya.assistant import Assistant
from sahaya.privacy import redact

def chat(audio, typed, bot):
    bot = bot or Assistant()
    try:
        heard = speech.transcribe(audio) if audio else (typed or "").strip()
    except Exception:
        logging.exception("Speech recognition failed")
        return "", "Could not process the audio. Please type instead.", None, bot
    if not heard:
        return "", "Nothing heard. Please try again.", None, bot
    answer = bot.reply(heard)
    try:
        voice = speech.speak(answer.split("Sources:")[0], bot.lang)
    except Exception:
        logging.exception("Spoken reply failed")
        voice = None
    return redact(heard), answer, voice, bot


def translate(text, direction):
    if not (text or "").strip():
        return "Enter some text first.", None
    source, target = ("en", "kn") if direction == "English to Kannada" else ("kn", "en")
    try:
        result = speech.translate(redact(text.strip()), source, target)
    except Exception:
        logging.exception("Translation failed")
        return "Translation failed. Check the internet connection and the terminal message.", None
    try:
        return result, speech.speak(result, target)
    except Exception:
        logging.exception("Spoken translation failed")
        return result, None


with gr.Blocks(title="SahayaVani", delete_cache=(600, 600), analytics_enabled=False) as demo:
    gr.Markdown("# SahayaVani\nSafe digital help in Kannada and English\n\n"
                "Practice mode: no real payments are made. Never share your OTP or PIN.")
    state = gr.State()
    with gr.Tab("Talk"):
        mic = gr.Audio(sources=["microphone"], type="filepath", label="Speak")
        box = gr.Textbox(label="Or type your question", max_length=500)
        go = gr.Button("Ask", variant="primary")
        heard = gr.Textbox(label="You said")
        out = gr.Textbox(label="Assistant", lines=12)
        voice = gr.Audio(label="Listen", autoplay=True)
        for event in (go.click, box.submit, mic.stop_recording):
            event(chat, [mic, box, state], [heard, out, voice, state]).then(
                lambda: (None, ""), None, [mic, box])
    with gr.Tab("Translate"):
        way = gr.Radio(["English to Kannada", "Kannada to English"], value="English to Kannada", label="Direction")
        src = gr.Textbox(label="Text (sent to an online translator; no private details)", max_length=500, lines=3)
        btn = gr.Button("Translate", variant="primary")
        dst = gr.Textbox(label="Translation", lines=3)
        say = gr.Audio(label="Listen")
        btn.click(translate, [src, way], [dst, say])
    with gr.Tab("Check a QR or screenshot"):
        img = gr.Image(type="pil", sources=["upload", "webcam"], label="Picture")
        result = gr.Textbox(label="Result", lines=4)
        gr.Button("Check this picture", variant="primary").click(
            lambda i: vision.check_image(i) if i else "Add a picture.", img, result)

if __name__ == "__main__":
    demo.launch(server_name="127.0.0.1", share=False, max_file_size="5mb", inbrowser=True)
