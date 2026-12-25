"""Speech (local Whisper), spoken replies (gTTS) and online translation."""
import json
import logging
import os
import tempfile
from functools import lru_cache
from urllib.parse import urlencode
from urllib.request import urlopen


@lru_cache(maxsize=1)
def _whisper():
    from faster_whisper import WhisperModel
    return WhisperModel(os.getenv("SAHAYA_WHISPER", "small"), device="cpu", compute_type="int8")


def transcribe(path, language=None):
    segments, info = _whisper().transcribe(path, language=language, beam_size=5)
    if language is None and info.language not in ("en", "kn"):
        # Auto mode supports two languages only; retry as Kannada.
        segments, _ = _whisper().transcribe(path, language="kn", beam_size=5)
    return " ".join(s.text for s in segments).strip()


def speak(text, lang="kn"):
    from gtts import gTTS
    out = tempfile.NamedTemporaryFile(suffix=".mp3", delete=False).name
    gTTS(text, lang=lang).save(out)
    return out


def translate(text, source, target):
    """Google first, MyMemory as backup. Callers must redact numbers first."""
    try:
        from deep_translator import GoogleTranslator
        result = GoogleTranslator(source=source, target=target).translate(text)
        if result:
            return result
    except Exception:
        logging.exception("Google translation failed; trying MyMemory")
    query = urlencode({"q": text, "langpair": f"{source}|{target}"})
    with urlopen(f"https://api.mymemory.translated.net/get?{query}", timeout=15) as response:
        data = json.load(response)
    if str(data.get("responseStatus")) != "200":
        raise RuntimeError("Translation service refused the request")
    return data["responseData"]["translatedText"]
