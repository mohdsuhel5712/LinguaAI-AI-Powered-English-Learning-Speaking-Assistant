import json
from pathlib import Path


def load_conversations():
    data_path = Path(__file__).parent.parent / "data" / "conversation.json"

    with open(data_path, "r", encoding="utf-8") as file:
        conversations = json.load(file)

    return conversations


def create_training_text(conversations):
    training_texts = []

    for item in conversations:
        text = (
            f"User: {item['input']}\n"
            f"Assistant: {item['response']}"
        )

        training_texts.append(text)

    return training_texts


if __name__ == "__main__":
    conversations = load_conversations()
    training_texts = create_training_text(conversations)

    print("Number of conversations:", len(conversations))

    print("\nFirst training example:\n")
    print(training_texts[0])