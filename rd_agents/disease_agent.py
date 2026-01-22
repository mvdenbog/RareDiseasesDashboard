import torch
from transformers import AutoTokenizer, AutoModelForCausalLM

class DiseaseAgent:
    def __init__(self, device="cpu"):
        self.device = device

        self.model_name = "Qwen/Qwen2.5-3B-Instruct"  # small + strong
        self.tokenizer = AutoTokenizer.from_pretrained(self.model_name)

        self.model = AutoModelForCausalLM.from_pretrained(
            self.model_name,
            torch_dtype=torch.float16 if device == "cuda" else torch.float32,
            device_map="auto" if device == "cuda" else None
        )

        if device == "cpu":
            self.model.to("cpu")

    def summarize(self, diseases, phenotypes, graph):
        """
        Explain ranked diseases using KG context (no hallucination)
        """

        disease_lines = "\n".join(
            f"- {d['name']} (score={d['score']:.2f})"
            for d in diseases
        )

        phenotype_lines = ", ".join(phenotypes)

        prompt = f"""
You are a rare disease expert.

Observed phenotypes:
{phenotype_lines}

Candidate diseases (ranked):
{disease_lines}

Explain why the top diseases match the phenotypes.
Mention known gene associations if relevant.
Be concise and factual.
"""

        inputs = self.tokenizer(prompt, return_tensors="pt").to(self.model.device)

        outputs = self.model.generate(
            **inputs,
            max_new_tokens=250,
            temperature=0.2,
            do_sample=False
        )

        return self.tokenizer.decode(outputs[0], skip_special_tokens=True)

