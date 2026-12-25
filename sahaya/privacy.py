import re


def redact(text):
    """Mask digit runs that could be an OTP, PIN, phone, card or account number."""
    return re.sub(r"\d(?:[ -]?\d){3,}", "[hidden]", text)
