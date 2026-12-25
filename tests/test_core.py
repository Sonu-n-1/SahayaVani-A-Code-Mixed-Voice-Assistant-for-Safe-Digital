from sahaya.answer import safe_for_sending
from sahaya.assistant import Assistant
from sahaya.scam import detect


def test_all_steps_in_other_language():
    assert "ಹಂತ 7" in Assistant().reply("how to recharge my phone")
    assert "Step 7" in Assistant().reply("ಫೋನ್ ರೀಚಾರ್ಜ್ ಹೇಗೆ ಮಾಡಲಿ")


def test_scam_warning():
    assert "1930" in Assistant().reply("Sir nimma OTP heli")


def test_safety_advice_is_not_flagged():
    assert not detect("Never share your OTP.")


def test_secrets_hidden():
    assert "4829" not in safe_for_sending("my pin is 4829")
