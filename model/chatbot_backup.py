
from pathlib import Path

import torch
from transformers import AutoTokenizer, AutoModelForCausalLM


class Chatbot:
    def __init__(self):
        base_dir = Path(__file__).parent.parent
        self.model_path = (
            base_dir / "models" / "saved_model" / "checkpoint-93"
        )

        print("Loading fine-tuned English AI model...")

        self.tokenizer = AutoTokenizer.from_pretrained(
    r"C:\Users\mohds\.cache\huggingface\hub\models--distilgpt2\snapshots\2290a62682d06624634c1f46a6ad5be0f47f38aa",
    local_files_only=True,
    use_fast=True
)

        self.model = AutoModelForCausalLM.from_pretrained(
            str(self.model_path)
        )

        if self.tokenizer.pad_token is None:
            self.tokenizer.pad_token = self.tokenizer.eos_token

        self.model.config.pad_token_id = self.tokenizer.pad_token_id

        self.model.eval()

        print("Fine-tuned model loaded successfully!")

    def generate_response(self, user_message):
        user_message = user_message.strip()

        if not user_message:
            return "Please enter a message."

        intent_response = self.handle_conversation(user_message)

        if intent_response:
            return intent_response

        return self.generate_knowledge_response(user_message)

    def handle_conversation(self, user_message):
        text = user_message.lower().strip()

        if text in ["hello", "hi", "hey", "hello there", "hi there"]:
            return "Hello! Nice to talk with you."

        if "my name is " in text:
            name = user_message[11:].strip()

            if name:
                return f"Nice to meet you, {name}."

            return "Nice to meet you!"

        if text in ["thanks", "thank you", "thanks a lot"]:
            return "You're welcome! I'm happy to help."

        if text in [
            "can you help me",
            "help me",
            "i need help",
            "please help me",
        ]:
            return "Of course! What would you like help with?"

        if text in ["i am confused", "im confused", "i'm confused"]:
            return (
                "That's okay. Tell me what you're confused about, "
                "and I'll explain it."
            )

        if text in ["goodbye", "bye", "bye bye", "see you", "see you later"]:
            return "Goodbye! Have a great day."

        if text in ["good night", "goodnight"]:
            return "Good night! Take care and sleep well."

        return None

    def generate_knowledge_response(self, user_message):
        prompt = f"User: {user_message.strip()}\nAssistant:"

        input_ids = self.tokenizer.encode(
            prompt,
            return_tensors="pt",
            add_special_tokens=False,
        )

        print("DEBUG prompt:", repr(prompt))
        print("DEBUG input shape:", tuple(input_ids.shape))
        print("DEBUG token count:", input_ids.shape[-1])
        print("DEBUG tokenizer:", type(self.tokenizer))
        print("DEBUG tokenizer length:", len(self.tokenizer))
        print("DEBUG model vocab size:", self.model.config.vocab_size)

        if input_ids.numel() == 0 or input_ids.shape[-1] == 0:
            return "I could not process that question. Please try again."

        attention_mask = torch.ones_like(input_ids)

        with torch.no_grad():
            output = self.model.generate(
                input_ids=input_ids,
                attention_mask=attention_mask,
                max_new_tokens=45,
                do_sample=True,
                temperature=0.6,
                top_p=0.85,
                repetition_penalty=1.3,
                no_repeat_ngram_size=3,
                eos_token_id=self.tokenizer.eos_token_id,
                pad_token_id=self.tokenizer.pad_token_id,
            )

        generated_tokens = output[0][input_ids.shape[-1]:]

        response = self.tokenizer.decode(
            generated_tokens,
            skip_special_tokens=True,
        ).strip()

        response = self.clean_response(response)

        if not response:
            return "I am still learning. Could you ask the question another way?"

        return response

    def clean_response(self, response):
        stop_tokens = [
            "\nUser:",
            "\nAssistant:",
            "User:",
            "Assistant:",
        ]

        for token in stop_tokens:
            if token in response:
                response = response.split(token)[0]

        response = response.strip()
        sentences = response.split(". ")

        if len(sentences) > 4:
            response = ". ".join(sentences[:4])

            if not response.endswith("."):
                response += "."

        return response
