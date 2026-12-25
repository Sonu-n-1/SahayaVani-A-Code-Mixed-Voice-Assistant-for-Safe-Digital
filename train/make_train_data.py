"""Write a SYNTHETIC starter train.csv. Replace or extend it with real, anonymised messages."""
import csv
from itertools import product

SCAM = [
    (["Sir", "Hello", "Dear customer", "Amma"],
     ["read out the verification number we just sent", "forward the secret code from your SMS",
      "your courier is stuck, pay the clearance charge", "your bank account closes tonight, open this link",
      "approve the request to get your refund", "install this support app so I can fix your phone",
      "you are selected for a reward, pay registration first", "your son is in trouble, transfer money urgently",
      "OTP heli, illa andre account band", "ee link click madi, KYC update madi",
      "police case ide, turant hana kalsi", "lottery gediddira, modalu fee kattri"]),
]
SAFE = [
    (["Amma", "Appa", "Hello", "Please"],
     ["did you recharge the phone", "send me the grocery list", "pay the milk bill tomorrow",
      "I will transfer the rent on Monday", "how do I reset my UPI PIN in the app",
      "do not give your OTP to callers", "current bill kattidya", "bank ge hogi passbook update madi",
      "ondu recharge plan heli", "your order was delivered today", "the pension office opens at ten",
      "call me when you reach the bank"]),
]

with open("train.csv", "w", newline="", encoding="utf-8") as f:
    out = csv.writer(f)
    out.writerow(["text", "label"])
    for label, groups in ((1, SCAM), (0, SAFE)):
        for starts, messages in groups:
            out.writerows((f"{a}, {b}", label) for a, b in product(starts, messages))
