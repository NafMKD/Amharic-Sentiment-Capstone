"""Gradio demo: anonymizes the input text and shows predictions from both models.

Usage: python app.py   (requires the trained models in models/)
"""
import sys

import gradio as gr
import joblib
import torch
from transformers import AutoTokenizer, AutoModelForSequenceClassification

sys.path.insert(0, ".")
from src.anonymizer import anonymize, find_pii  # noqa: E402

BERT_DIR = "models/bert-small-amharic-sentiment"
tfidf = joblib.load("models/tfidf_lr.joblib")
tok = AutoTokenizer.from_pretrained(BERT_DIR)
bert = AutoModelForSequenceClassification.from_pretrained(BERT_DIR).float().eval()


@torch.no_grad()
def analyse(text):
    safe = anonymize(text)
    pii = ", ".join(f"{k}: {len(v)}" for k, v in find_pii(text).items()) or "none"
    p_tfidf = dict(zip(tfidf.classes_, tfidf.predict_proba([safe])[0].round(3).tolist()))
    probs = torch.softmax(bert(**tok(safe, return_tensors="pt", truncation=True, max_length=128)).logits, -1)[0]
    p_bert = {bert.config.id2label[i]: round(float(p), 3) for i, p in enumerate(probs)}
    return safe, pii, p_tfidf, p_bert


demo = gr.Interface(
    fn=analyse,
    inputs=gr.Textbox(label="Amharic text", lines=3),
    outputs=[gr.Textbox(label="Anonymized text"), gr.Textbox(label="Detected personal data"),
             gr.Label(label="TF-IDF + Logistic Regression"), gr.Label(label="BERT-small-Amharic")],
    examples=["ቴሌብር በጣም ጥሩ አገልግሎት ነው በጣም አመሰግናለሁ", "ኔትወርኩ ቀኑን ሙሉ አይሰራም በጣም ያበሳጫል",
              "አዲሱ ጥቅል ዋጋው ስንት ነው?", "አበበ ደውልልኝ 0911234567 ላይ"],
    title="Amharic Sentiment Analysis: TF-IDF vs. BERT",
)

if __name__ == "__main__":
    demo.launch()
