"""Computer vision: explain payment QR codes and read screenshots of suspicious messages."""
from urllib.parse import parse_qs, urlparse

import cv2
import numpy as np
from PIL import Image, ImageOps

from . import scam

Image.MAX_IMAGE_PIXELS = 20_000_000  # guards against decompression bombs


def explain_qr(data):
    """Describe a decoded QR. The link is never opened."""
    url = urlparse(data)
    if url.scheme.lower() != "upi":
        return "ಎಚ್ಚರ: ಇದು UPI payment QR ಅಲ್ಲ. Link open ಮಾಡಬೇಡಿ. (Not a payment QR. Do not open it.)"
    q = parse_qs(url.query)
    name = q.get("pn", ["unknown"])[0][:60]
    upi_id = q.get("pa", ["unknown"])[0][:60]
    amount = q.get("am", ["not set"])[0][:12]
    amount = f"₹{amount}" if amount != "not set" else amount
    return (f"ಈ QR ನಿಮ್ಮ ಹಣವನ್ನು ಕಳುಹಿಸುತ್ತದೆ, ಪಡೆಯುವುದಿಲ್ಲ. (This QR SENDS your money.)\n"
            f"To: {name} ({upi_id}), amount: {amount}. Name shown in a QR can be fake.")


def read_qr(rgb):
    """zxing-cpp handles white-on-black codes and centre logos; OpenCV is the fallback."""
    gray = ImageOps.expand(rgb.convert("L"), border=40, fill=255)
    variants = (rgb, gray, ImageOps.invert(rgb))
    try:
        import zxingcpp
        for img in variants:
            found = zxingcpp.read_barcodes(img)
            if found:
                return found[0].text
    except ImportError:
        pass
    for img in variants:
        arr = np.array(img.convert("RGB"))
        data = cv2.QRCodeDetector().detectAndDecode(cv2.cvtColor(arr, cv2.COLOR_RGB2BGR))[0]
        if data:
            return data
    return ""


def check_image(image: Image.Image):
    rgb = image.convert("RGB")
    rgb.thumbnail((2000, 2000))
    data = read_qr(rgb)
    if data:
        return explain_qr(data)
    try:
        import pytesseract
        text = pytesseract.image_to_string(rgb, lang="eng+kan", timeout=20)
    except Exception:
        return "ಚಿತ್ರ ಓದಲು ಆಗಲಿಲ್ಲ. (No QR found, and text reading needs Tesseract. Upload the whole QR. This does not mean it is safe.)"
    if scam.detect(" ".join(text.split())):
        return scam.WARNING
    return "ಗೊತ್ತಿರುವ ಮೋಸದ ಸೂಚನೆ ಸಿಗಲಿಲ್ಲ. (No known scam sign found. It may still be unsafe.)"
