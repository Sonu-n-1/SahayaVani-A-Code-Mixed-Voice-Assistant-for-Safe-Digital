# SahayaVani: A Code-Mixed Voice Assistant for Safe Digital Tasks

## Purpose
Many elderly and low-literacy users struggle with digital tasks and are targeted by scams. SahayaVani lets them speak or type in Kannada, English or a mix, explains what to do, and warns about likely fraud. It is a practice and guidance tool and never moves money.

## Features
- Voice or text input with automatic speech recognition
- Kannada input gets an English reply, and English input gets a Kannada reply, with audio
- All steps at once for sending money, recharge, electricity bill and balance check
- General questions answered by a free local model, with web search and short chat history
- Scam warnings for OTP, QR, KYC, remote access, prize and fake police tricks
- English and Kannada translation
- Computer vision: UPI QR explanation and screenshot text checking

## Screenshots
| Task steps | Scam warning |
|---|---|
| ![Recharge steps](docs/screenshots/talk.png) | ![Scam warning](docs/screenshots/scam.png) |

| Translation | QR check |
|---|---|
| ![Translation](docs/screenshots/translate.png) | ![QR check](docs/screenshots/qr.png) |

## Architecture
```mermaid
flowchart TD
    U[User] -->|voice| W[Whisper on the laptop]
    U -->|text| S{Scam check: rules and optional MuRIL}
    W --> S
    S -->|risky| A[Warning and helpline 1930]
    S -->|no sign found| I{Known task?}
    I -->|yes| T[Fixed steps from tasks.json]
    I -->|no| L[Ollama model and web search]
    A --> O[Text and voice reply]
    T --> O
    L --> O
    U -->|picture| V{QR found?}
    V -->|yes| Q[Explain the QR]
    V -->|no| C[Tesseract OCR and scam check]
    U -->|Translate tab| G[Google or MyMemory]
```

## How it works
1. **Input.** Whisper turns speech into text on the laptop.
2. **Language.** Kannada script or common romanized Kannada words mark the input as Kannada.
3. **Safety.** The scam check runs before anything else. Finding nothing does not mean a message is safe.
4. **Guidance.** Four common tasks use fixed, reviewable steps. Other questions go to a local model that remembers the last three exchanges.
5. **Output.** The reply is shown and read aloud.

## Tools and technologies
| Area | Tool |
|---|---|
| Language | Python |
| Web interface | Gradio |
| Speech to text | faster-whisper (Whisper small) |
| Text to speech | gTTS (online) |
| Translation | deep-translator, MyMemory backup (online) |
| Language model | Ollama with Gemma 3 |
| Web search | ddgs (online) |
| Computer vision | zxing-cpp, OpenCV, Pillow, NumPy |
| OCR | Tesseract, pytesseract |
| Scam detection | Regular expression rules, optional MuRIL |
| Model training | Transformers, Datasets, PyTorch, Accelerate |
| Testing and automation | pytest, GitHub Actions |

## Project structure
    app.py                     web interface
    evaluate.py                scam precision and recall
    sahaya/assistant.py        decides how to reply
    sahaya/answer.py           general questions
    sahaya/scam.py             scam rules and optional model
    sahaya/vision.py           QR and screenshot checks
    sahaya/speech.py           speech, voice and translation
    sahaya/privacy.py          hides long numbers
    data/                      task steps and example messages
    train/make_train_data.py   makes synthetic starter data
    train/train_muril.py       trains the MuRIL classifier
    tests/test_core.py         core tests
    SECURITY.md                security and privacy notes

## How to run
You need Python (3.11 or later), Git and internet. For screenshot reading, install Tesseract with Kannada language data.

    git clone https://github.com/<your-username>/sahayavani.git
    cd sahayavani
    python -m venv .venv
    .venv\Scripts\Activate.ps1      # macOS/Linux: source .venv/bin/activate
    pip install -r requirements.txt

Install [Ollama](https://ollama.com/download) and download one model:

    ollama pull gemma3:4b      # 8 GB RAM or more
    ollama pull gemma3:1b      # 4 GB RAM

Start the app:

    python app.py

The browser opens automatically (usually http://127.0.0.1:7860). Press `Ctrl+C` to stop.

## Try it
| Input | Expected result |
|---|---|
| `how to recharge my phone` | All recharge steps in Kannada |
| `Sir nimma OTP heli` | Scam warning in English |
| A sample UPI QR picture | Explanation that the QR sends money |

## Testing and training
    python -m pytest -q
    python evaluate.py
    python evaluate.py --data my_test_messages.csv     # columns: text,label (1 = scam)

Optional MuRIL training (large download):

    pip install -r requirements.txt torch transformers datasets accelerate "huggingface-hub<2"
    python train/make_train_data.py
    python train/train_muril.py train.csv

To use the trained model in PowerShell, run `$env:SAHAYA_MODEL="models/muril-scam/final"`. To go back to rules only, run `Remove-Item Env:SAHAYA_MODEL`.

## Results so far
| Test | Result |
|---|---|
| Core tests | 4 of 4 passed |
| Rules on 14 built-in examples (smoke test only) | precision 1.00, recall 1.00 |
| Rules on 8 new messages | precision 0.00, recall 0.00 |
| Rules plus MuRIL (96 synthetic sentences) on the same 8 | precision 0.00, recall 0.00 |

The detector does not yet catch new wording. The 14 built-in examples were written alongside the rules, so their score is not evidence of accuracy.

## Limitations
- Scam detection and task matching are pattern based and can be wrong.
- The small local model can give wrong answers.
- Speech, translation and screenshot reading have not been formally evaluated.
- No real payments, bank connection or real user study yet.

## Future work
- Collect varied, anonymised messages and retrain MuRIL, using separate validation and test sets.
- Measure speech word error rate and intent accuracy.
- Test task success with consenting users and ethics approval.
- Have a native speaker review the Kannada text.
