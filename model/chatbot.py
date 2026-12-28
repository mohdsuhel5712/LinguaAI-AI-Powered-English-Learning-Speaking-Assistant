
from pathlib import Path

import torch
from transformers import AutoTokenizer, AutoModelForCausalLM


class Chatbot:
    def __init__(self):
        self.base_dir = Path(__file__).resolve().parent.parent

        # Prefer the newly trained model.
        self.new_model_path = (
            self.base_dir / "models" / "saved_model_v2"
        )

        # Preserve compatibility with the previous checkpoint.
        self.old_model_path = (
            self.base_dir
            / "models"
            / "saved_model"
            / "checkpoint-93"
        )

        if self.new_model_path.exists():
            self.model_path = self.new_model_path
            self.using_new_model = True
        else:
            self.model_path = self.old_model_path
            self.using_new_model = False

        print(f"Loading chatbot model from: {self.model_path}")

        # The new training script saves its tokenizer with the model.
        if self.using_new_model:
            tokenizer_path = self.model_path
        else:
            # Local DistilGPT-2 tokenizer used by the old checkpoint.
            tokenizer_path = (
                Path.home()
                / ".cache"
                / "huggingface"
                / "hub"
                / "models--distilgpt2"
                / "snapshots"
                / "2290a62682d06624634c1f46a6ad5be0f47f38aa"
            )

        if not self.model_path.exists():
            raise FileNotFoundError(
                f"Model directory not found: {self.model_path}"
            )

        if not tokenizer_path.exists():
            raise FileNotFoundError(
                f"Tokenizer directory not found: {tokenizer_path}"
            )

        self.tokenizer = AutoTokenizer.from_pretrained(
            str(tokenizer_path),
            local_files_only=True,
            use_fast=True,
        )

        self.model = AutoModelForCausalLM.from_pretrained(
            str(self.model_path),
            local_files_only=True,
        )

        if self.tokenizer.pad_token is None:
            self.tokenizer.pad_token = self.tokenizer.eos_token

        self.model.config.pad_token_id = (
            self.tokenizer.pad_token_id
        )

        self.device = torch.device("cpu")
        self.model.to(self.device)
        self.model.eval()

        if len(self.tokenizer) != self.model.config.vocab_size:
            raise ValueError(
                "Tokenizer vocabulary and model vocabulary do not match."
            )

        print(
            "Loaded model:",
            "saved_model_v2" if self.using_new_model
            else "checkpoint-93",
        )
        print("Tokenizer vocabulary:", len(self.tokenizer))
        print("Chatbot ready!")

    def generate_response(self, user_message):
        if not isinstance(user_message, str):
            return "Please enter a valid text message."

        user_message = user_message.strip()

        if not user_message:
            return "Please enter a message."

        intent_response = self.handle_conversation(user_message)

        if intent_response is not None:
            return intent_response

        return self.generate_knowledge_response(user_message)

    def handle_conversation(self, user_message):
        text = user_message.lower().strip()
        normalized = text.rstrip("!.,? ")

        greetings = {
            "hello",
            "hi",
            "hey",
            "hello there",
            "hi there",
            "good morning",
            "good afternoon",
            "good evening",
        }

        if normalized in greetings:
            return "Hello! Nice to talk with you. How can I help you today?"

        if normalized.startswith("my name is "):
            name = user_message.strip()[len("my name is "):].strip()
            if name:
                return f"Nice to meet you, {name}."
            return "Nice to meet you!"

        if normalized in {
            "thanks",
            "thank you",
            "thanks a lot",
            "thank you so much",
        }:
            return "You're welcome! I'm happy to help."

        if normalized in {
            "can you help me",
            "help me",
            "i need help",
            "please help me",
        }:
            return "Of course! What would you like help with?"

        if normalized in {
            "i am confused",
            "im confused",
            "i'm confused",
        }:
            return (
                "That's okay. Tell me what you're confused about, "
                "and I'll explain it step by step."
            )

        if normalized in {
            "goodbye",
            "bye",
            "bye bye",
            "see you",
            "see you later",
        }:
            return "Goodbye! Have a great day."

        if normalized in {"good night", "goodnight"}:
            return "Good night! Take care and sleep well."

        return None

    def generate_knowledge_response(self, user_message):
        prompt = f"User: {user_message.strip()}\nAssistant:"

        inputs = self.tokenizer(
            prompt,
            return_tensors="pt",
            add_special_tokens=False,
        )

        inputs = {
            key: value.to(self.device)
            for key, value in inputs.items()
        }

        if inputs["input_ids"].shape[-1] == 0:
            return "I could not process that question. Please try again."

        try:
            with torch.no_grad():
                output = self.model.generate(
                    **inputs,
                    max_new_tokens=20,
                    do_sample=True,
                    temperature=0.7,
                    top_p=0.9,
                    repetition_penalty=1.5,
                    no_repeat_ngram_size=3,
                    eos_token_id=self.tokenizer.eos_token_id,
                    pad_token_id=self.tokenizer.pad_token_id,
                )

            prompt_length = inputs["input_ids"].shape[-1]
            generated_tokens = output[0][prompt_length:]

            response = self.tokenizer.decode(
                generated_tokens,
                skip_special_tokens=True,
            ).strip()

            response = self.clean_response(response)

            if not response:
                return (
                    "I'm still learning. Could you ask that "
                    "question another way?"
                )

            return response

        except (RuntimeError, ValueError) as error:
            print(f"Generation error: {error}")
            return (
                "I couldn't generate an answer just now. "
                "Please try asking in a different way."
            )

    def clean_response(self, response):
        stop_markers = [
            "\nUser:",
            "\nAssistant:",
            "User:",
            "Assistant:",
        ]

        for marker in stop_markers:
            if marker in response:
                response = response.split(marker, 1)[0]

        response = response.strip()

        # Remove repeated consecutive sentences.
        sentences = [
            sentence.strip()
            for sentence in response.split(".")
            if sentence.strip()
        ]

        unique_sentences = []
        previous_sentence = None

        for sentence in sentences:
            normalized = " ".join(sentence.lower().split())

            if normalized != previous_sentence:
                unique_sentences.append(sentence)
                previous_sentence = normalized

        response = ". ".join(unique_sentences).strip()

        if len(response) > 1 and response[-1] not in ".!?":
            response += "."

        return response
