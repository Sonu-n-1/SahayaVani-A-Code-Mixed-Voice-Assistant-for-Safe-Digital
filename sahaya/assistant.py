"""Scam check first, then verified task steps, then general answers."""
import json
import logging
import re
from pathlib import Path

from . import answer, scam

TASKS = json.loads((Path(__file__).parent.parent / "data/tasks.json").read_text(encoding="utf-8"))
# True: Kannada input gets an English reply and English input gets Kannada. False: same language.
REPLY_IN_OTHER_LANGUAGE = True
KANNADA = (r"[\u0C80-\u0CFF]|\b(ge|nanage|nanna|nimma|beku|kals\w*|kalis\w*|madbeku|hege|heli|kodi|"
           r"eshtu|ide|idaare|avru|yarigu)\b")
NO_ANSWER = {
    "en": "I can't answer general questions right now. Check that Ollama is running and a model is downloaded.",
    "kn": "ಈಗ ಸಾಮಾನ್ಯ ಪ್ರಶ್ನೆಗೆ ಉತ್ತರಿಸಲು ಆಗುತ್ತಿಲ್ಲ. Ollama ಚಾಲನೆಯಲ್ಲಿದೆಯಾ ಮತ್ತು model download ಆಗಿದೆಯಾ ನೋಡಿ.",
}


def intent(text):
    t = text.lower()
    for name, task in TASKS.items():
        if name != "send_money" and any(k in t for k in task["keywords"]):
            return name
    if any(k in t for k in TASKS["send_money"]["keywords"]) or re.search(r"\bsend\b.*(money|rupees|₹)", t):
        return "send_money"
    return None


class Assistant:
    def __init__(self):
        self.lang, self.history = "en", []

    def reply(self, text):
        text = text.strip()[:2000]
        is_kannada = bool(re.search(KANNADA, text.lower()))
        self.lang = "kn" if is_kannada != REPLY_IN_OTHER_LANGUAGE else "en"
        if scam.detect(text):
            kn, en = scam.WARNING.split("\n")
            return kn if self.lang == "kn" else en.strip("()")
        task = intent(text)
        if task:
            label = "ಹಂತ" if self.lang == "kn" else "Step"
            return "\n".join(f"{label} {n}: {s}" for n, s in enumerate(TASKS[task][self.lang], 1))
        try:
            return answer.ask(text, is_kannada, self.lang, self.history)
        except Exception:
            logging.exception("General answer failed")
            return NO_ANSWER[self.lang]
