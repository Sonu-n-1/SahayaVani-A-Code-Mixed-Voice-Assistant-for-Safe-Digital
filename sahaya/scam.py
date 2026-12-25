"""Hybrid scam detector: explainable rules, plus an optional fine-tuned MuRIL model."""
import os
import re

SHARE = r"(share|tell|send|give|forward|kodi|heli|kalsi|kelt|kel[uo]|bhej|ಹೇಳಿ|ಕೊಡಿ|ಕಳುಹಿಸಿ|ಕೇಳ್|ಹೇಳು|ಕಳಿಸಿ)"
SECRET = r"(otp|pin|cvv|password|o\.t\.p|ಒಟಿಪಿ|ಓಟಿಪಿ|ಓ ಟಿ ಪಿ|ಪಿನ್)"
RULES = {
    "secret_request": [rf"{SECRET}.*{SHARE}", rf"{SHARE}.*{SECRET}"],
    "receive_money_trick": [r"(scan|qr|pin).*(receive|refund|cashback|baratte|sigutte|ಪಡೆಯ)",
                            r"(receive|refund|cashback).*(scan|qr|pin)"],
    "remote_access": [r"anydesk|teamviewer|quicksupport|screen ?shar"],
    "kyc_or_block": [r"(kyc|account|sim).*(block|suspend|expire|band)",
                     r"(electricity|power|current).*(disconnect|cut).*(tonight|today)"],
    "prize": [r"(won|winner|lottery|prize|gedd).*(fee|pay|click|claim|lakh)"],
    "fake_authority": [r"(police|cbi|customs|digital arrest).*(money|transfer|pay|arrest|hana)"],
}
# A warning such as "never share your OTP" is safe. Only that sentence is skipped.
SAFE = r"(do not|don't|never)\s+(share|tell|give)|share\s+(maadbedi|madbedi)|ಹಂಚಿಕೊಳ್ಳಬೇಡಿ"
_model = None


def _model_score(text):
    global _model
    path = os.getenv("SAHAYA_MODEL")
    if not path:
        return 0.0
    if _model is None:
        from transformers import pipeline
        _model = pipeline("text-classification", model=path, top_k=None)
    scores = _model([text], truncation=True)[0]
    return next((s["score"] for s in scores if s["label"] == "LABEL_1"), 0.0)


def detect(text):
    """Return the list of reasons the text looks like a scam (empty if none found)."""
    sentences = re.split(r"[.!?\n]+", text.lower()[:2000])
    risky = " ".join(s for s in sentences if not re.search(SAFE, s))
    hits = [name for name, pats in RULES.items() if any(re.search(p, risky) for p in pats)]
    if not hits and _model_score(text[:2000]) > 0.8:
        hits = ["model_flag"]
    return hits


WARNING = ("ನಿಲ್ಲಿ! ಇದು ಮೋಸ ಇರಬಹುದು. OTP, PIN ಯಾರಿಗೂ ಹೇಳಬೇಡಿ. ಹಣ ಪಡೆಯಲು QR scan ಅಥವಾ PIN ಬೇಕಿಲ್ಲ. "
           "ಸಹಾಯಕ್ಕೆ 1930 ಗೆ call ಮಾಡಿ.\n(Stop! This may be a scam. Call 1930, India's cyber fraud helpline.)")
