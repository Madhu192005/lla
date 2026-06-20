import pandas as pd
from sklearn.model_selection import train_test_split
from datasets import Dataset
from transformers import (
    DistilBertTokenizer,
    DistilBertForSequenceClassification,
    TrainingArguments,
    Trainer
)
import sys
import os
# Add the project path to sys.path to import from utils
sys.path.append(os.path.join(os.getcwd(), "linux-log", "linux-log"))
from utils.gcs import upload_model_to_gcs

# Load dataset
df = pd.read_csv("data/logs.csv")

label_map = {
    "INFO": 0,
    "WARNING": 1,
    "ERROR": 2,
    "CRITICAL": 3
}

df["label"] = df["severity"].map(label_map)

# Split dataset
train_df, test_df = train_test_split(
    df,
    test_size=0.2,
    random_state=42,
    stratify=df["label"]
)

# Convert to HF dataset
train_dataset = Dataset.from_pandas(train_df)
test_dataset = Dataset.from_pandas(test_df)

# Tokenizer
tokenizer = DistilBertTokenizer.from_pretrained(
    "distilbert-base-uncased"
)

def tokenize(batch):
    return tokenizer(
        batch["message"],
        truncation=True,
        padding="max_length",
        max_length=32
    )

train_dataset = train_dataset.map(tokenize, batched=True)
test_dataset = test_dataset.map(tokenize, batched=True)

# Model
model = DistilBertForSequenceClassification.from_pretrained(
    "distilbert-base-uncased",
    num_labels=4
)

training_args = TrainingArguments(
    output_dir="./results",
    eval_strategy="epoch",
    save_strategy="epoch",
    num_train_epochs=1,
    learning_rate=2e-5,
    per_device_train_batch_size=2,
    per_device_eval_batch_size=2,
    weight_decay=0.01,
    logging_steps=10,
    load_best_model_at_end=True
)

trainer = Trainer(
    model=model,
    args=training_args,
    train_dataset=train_dataset,
    eval_dataset=test_dataset
)

trainer.train()

# Save model
model.save_pretrained("model")
tokenizer.save_pretrained("model")

# Optional GCS Upload
BUCKET_NAME = os.getenv("GCS_BUCKET_NAME")
if BUCKET_NAME:
    print(f"Uploading model to GCS bucket: {BUCKET_NAME}")
    upload_model_to_gcs(BUCKET_NAME, "model", f"models/v{pd.Timestamp.now().strftime('%Y%m%d%H%M')}")

print("Model saved successfully.")