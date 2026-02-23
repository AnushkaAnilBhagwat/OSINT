import torch
from transformers import AutoTokenizer, AutoModelForSeq2SeqLM
import streamlit as st

# -----------------------------
# Load model once (VERY IMPORTANT for Streamlit)
# -----------------------------
@st.cache_resource
def load_model():
    model_name = "google/flan-t5-base"

    tokenizer = AutoTokenizer.from_pretrained(model_name)
    model = AutoModelForSeq2SeqLM.from_pretrained(model_name)

    device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
    model = model.to(device)

    return tokenizer, model, device


tokenizer, model, device = load_model()


# -----------------------------
# Summarization Function
# -----------------------------
def summarize(text: str) -> str:

    if not text or len(text.strip()) < 200:
        return "Article too short to summarize."

    # Prevent token overflow
    text = text[:3000]

    prompt = (
        "Provide a concise 5–7 sentence intelligence-style summary "
        "highlighting key military developments, platforms, nations involved, "
        "and strategic implications:\n\n"
        + text
    )

    inputs = tokenizer(
        prompt,
        return_tensors="pt",
        truncation=True,
        max_length=1024
    ).to(device)

    try:
        outputs = model.generate(
            **inputs,
            max_length=180,
            min_length=60,
            num_beams=4,
            early_stopping=True
        )

        summary = tokenizer.decode(
            outputs[0],
            skip_special_tokens=True
        )

        if len(summary.strip()) < 20:
            return "Summary unavailable."

        return summary

    except Exception as e:
        print("Summarization error:", e)
        return "Error generating summary."
