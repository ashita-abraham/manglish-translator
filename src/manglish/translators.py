"""Models that turn one Manglish sentence into English."""

import os
from typing import Protocol

PROMPT = (
    "Translate this Manglish message (Malayalam typed in English letters) into "
    "natural English. Reply with only the translation.\n\nMessage: {text}"
)


class Translator(Protocol):
    def translate(self, text: str) -> str: ...


class CopyTranslator:
    """Returns the input unchanged. Any real model has to beat this."""

    def translate(self, text: str) -> str:
        return text


class HuggingFaceTranslator:
    """An open chat model run locally or on a GPU notebook."""

    def __init__(self, model_name: str):
        import torch
        from transformers import AutoModelForCausalLM, AutoTokenizer

        self.torch = torch
        self.tokenizer = AutoTokenizer.from_pretrained(model_name)
        self.model = AutoModelForCausalLM.from_pretrained(
            model_name, dtype="auto", device_map="auto"
        )

    def translate(self, text: str) -> str:
        inputs = self.tokenizer.apply_chat_template(
            [{"role": "user", "content": PROMPT.format(text=text)}],
            add_generation_prompt=True,
            return_dict=True,
            return_tensors="pt",
        ).to(self.model.device)
        with self.torch.inference_mode():
            output = self.model.generate(**inputs, max_new_tokens=80, do_sample=False)
        new_tokens = output[0][inputs["input_ids"].shape[1]:]
        return self.tokenizer.decode(new_tokens, skip_special_tokens=True).strip()


class ApiTranslator:
    """Any provider with an OpenAI-compatible API.

    Reads OPENAI_API_KEY, and OPENAI_BASE_URL for other providers.
    """

    def __init__(self, model_name: str):
        from openai import OpenAI

        if not os.environ.get("OPENAI_API_KEY"):
            raise RuntimeError("Set OPENAI_API_KEY before using --backend api")
        self.client = OpenAI()
        self.model_name = model_name

    def translate(self, text: str) -> str:
        response = self.client.chat.completions.create(
            model=self.model_name,
            messages=[{"role": "user", "content": PROMPT.format(text=text)}],
        )
        return (response.choices[0].message.content or "").strip()


def build_translator(backend: str, model_name: str | None) -> Translator:
    if backend == "copy":
        return CopyTranslator()
    if not model_name:
        raise ValueError(f"--model is required for the {backend} backend")
    if backend == "hf":
        return HuggingFaceTranslator(model_name)
    if backend == "api":
        return ApiTranslator(model_name)
    raise ValueError(f"unknown backend {backend!r}")
