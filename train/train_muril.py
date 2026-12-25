"""Fine-tune MuRIL. CSV columns: text,label (1 = scam). Keep test data separate."""
import sys

from datasets import load_dataset
from transformers import AutoModelForSequenceClassification, AutoTokenizer, Trainer, TrainingArguments

name = "google/muril-base-cased"
tok = AutoTokenizer.from_pretrained(name)
data = load_dataset("csv", data_files=sys.argv[1])["train"].map(
    lambda x: tok(x["text"], truncation=True, max_length=128), batched=True)
model = AutoModelForSequenceClassification.from_pretrained(name, num_labels=2)
args = TrainingArguments("models/muril-scam", num_train_epochs=4, per_device_train_batch_size=16,
                         learning_rate=2e-5, report_to="none")
Trainer(model=model, args=args, train_dataset=data, processing_class=tok).train()
model.save_pretrained("models/muril-scam/final")
tok.save_pretrained("models/muril-scam/final")
