from pathlib import Path

from datasets import Dataset
from transformers import (
    AutoTokenizer,
    AutoModelForCausalLM,
    TrainingArguments,
    Trainer,
    DataCollatorForLanguageModeling
)

from tokenizer import load_conversations, create_training_text


# --------------------------------------------------
# 1. Configuration
# --------------------------------------------------

MODEL_NAME = "distilgpt2"

BASE_DIR = Path(__file__).parent.parent
OUTPUT_DIR = BASE_DIR / "models" / "saved_model_v2"


# --------------------------------------------------
# 2. Load our small conversation dataset
# --------------------------------------------------

print("Loading conversation dataset...")

conversations = load_conversations()

training_texts = create_training_text(conversations)

print(f"Number of conversations: {len(training_texts)}")


# --------------------------------------------------
# 3. Convert Python list → Hugging Face Dataset
# --------------------------------------------------

dataset = Dataset.from_dict({
    "text": training_texts
})

print("Dataset created successfully.")


# --------------------------------------------------
# 4. Load tokenizer
# --------------------------------------------------

print("Loading tokenizer...")

tokenizer = AutoTokenizer.from_pretrained(
    MODEL_NAME
)

# GPT-2 does not have a separate padding token.
tokenizer.pad_token = tokenizer.eos_token


# --------------------------------------------------
# 5. Tokenize dataset
# --------------------------------------------------

def tokenize_function(examples):

    return tokenizer(
        examples["text"],
        truncation=True,
        max_length=128,
        padding="max_length"
    )


print("Tokenizing dataset...")

tokenized_dataset = dataset.map(
    tokenize_function,
    batched=True,
    remove_columns=["text"]
)

print("Tokenization completed.")


# --------------------------------------------------
# 6. Load pretrained model
# --------------------------------------------------

print("Loading pretrained model...")

model = AutoModelForCausalLM.from_pretrained(
    MODEL_NAME
)

model.config.pad_token_id = tokenizer.pad_token_id


# --------------------------------------------------
# 7. Data collator
# --------------------------------------------------

data_collator = DataCollatorForLanguageModeling(
    tokenizer=tokenizer,
    mlm=False
)


# --------------------------------------------------
# 8. Training configuration
# --------------------------------------------------

training_args = TrainingArguments(
    output_dir=str(OUTPUT_DIR),

    num_train_epochs=3,

    per_device_train_batch_size=2,

    gradient_accumulation_steps=2,

    learning_rate=5e-5,

    weight_decay=0.01,

    logging_steps=5,

    save_strategy="epoch",

    report_to="none",

    fp16=False
)


# --------------------------------------------------
# 9. Create Trainer
# --------------------------------------------------

trainer = Trainer(
    model=model,

    args=training_args,

    train_dataset=tokenized_dataset,

    data_collator=data_collator
)


# --------------------------------------------------
# 10. Start training
# --------------------------------------------------

print("\nStarting fine-tuning...\n")

trainer.train()


# --------------------------------------------------
# 11. Save model
# --------------------------------------------------

print("\nSaving fine-tuned model...")

trainer.save_model(str(OUTPUT_DIR))

tokenizer.save_pretrained(str(OUTPUT_DIR))

print("\nTraining completed successfully!")

print(f"Model saved to: {OUTPUT_DIR}")