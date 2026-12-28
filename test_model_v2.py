
from pathlib import Path
import torch
from transformers import AutoTokenizer, AutoModelForCausalLM

BASE_DIR = Path(__file__).parent
MODEL_PATH = BASE_DIR / "models" / "saved_model_v2"

print("Loading new model...")
tokenizer = AutoTokenizer.from_pretrained(
    str(MODEL_PATH),
    local_files_only=True
)
model = AutoModelForCausalLM.from_pretrained(
    str(MODEL_PATH),
    local_files_only=True
)

model.eval()
print("Model loaded successfully!\n")

questions = [
    "What is Python?",
    "What is machine learning?",
    "What is a neural network?",
    "What is Flask?",
    "What is the difference between a list and a tuple?",
    "How can I learn programming?",
]

for question in questions:
    prompt = f"User: {question}\nAssistant:"
    inputs = tokenizer(prompt, return_tensors="pt")

    with torch.no_grad():
        output = model.generate(
            **inputs,
            max_new_tokens=60,
            do_sample=False,
            pad_token_id=tokenizer.eos_token_id,
            eos_token_id=tokenizer.eos_token_id,
        )

    new_tokens = output[0][inputs["input_ids"].shape[1]:]
    answer = tokenizer.decode(
        new_tokens, skip_special_tokens=True
    ).strip()

    for stop in ["\nUser:", "\nAssistant:"]:
        if stop in answer:
            answer = answer.split(stop)[0].strip()

    print(f"QUESTION: {question}")
    print(f"ANSWER: {answer or '[No answer generated]'}")
    print("-" * 60)
