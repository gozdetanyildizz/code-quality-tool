# code_quality_tool/ai_refactor.py

from typing import Dict
import re

try:
    from transformers import AutoTokenizer, AutoModelForCausalLM, pipeline
except Exception:
    AutoTokenizer = None
    AutoModelForCausalLM = None
    pipeline = None


def extract_function_only(text: str) -> str:
    matches = re.findall(r"(def\s+\w+\s*\([^)]*\)\s*:[\s\S]+)", text)
    if matches:
        return matches[0].strip()
    return text.strip()


class AIRefactorEngine:

    def __init__(self, model_name: str = "deepseek-ai/deepseek-coder-1.3b-instruct", device: str = "cpu"):
        if AutoTokenizer is None:
            raise ImportError(
                "AI refaktör için requirements:\n"
                "pip install transformers accelerate sentencepiece"
            )

        print(f"[AI] Model yükleniyor: {model_name}")

        # CPU-friendly, trust_remote_code gerekmez
        self.tokenizer = AutoTokenizer.from_pretrained(
            model_name
        )

        self.model = AutoModelForCausalLM.from_pretrained(
            model_name
        )

        self.pipe = pipeline(
            "text-generation",
            model=self.model,
            tokenizer=self.tokenizer,
            do_sample=True,
            top_p=0.9,
            temperature=0.25,
            device_map="auto" if device != "cpu" else None
        )

        print("[AI] Model başarıyla yüklendi.")

    # ---------------------------------------------------

    def build_prompt(self, source: str, smell: Dict) -> str:
        return (
            "Rewrite the function BELOW into a refactored, shorter, cleaner, more maintainable Python function.\n"
            "Rules:\n"
            "- Do NOT output explanations.\n"
            "- Output ONLY valid Python code.\n"
            "- Do NOT repeat original code.\n"
            "- Reduce nesting + complexity.\n"
            "- Improve naming.\n"
            "- Extract helper functions if needed.\n\n"
            f"Original Function:\n{source}\n"
        )

    # ---------------------------------------------------

    def suggest_refactor(self, source: str, smell: Dict, max_new_tokens: int = 220) -> str:
        prompt = self.build_prompt(source, smell)

        out = self.pipe(
            prompt,
            max_new_tokens=max_new_tokens,
        )

        raw = out[0]["generated_text"]
        return extract_function_only(raw)
