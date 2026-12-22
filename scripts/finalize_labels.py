"""Convert the annotated spreadsheet into the labelled dataset.

Usage:  python scripts/finalize_labels.py
Input:  data/youtube/annotation.xlsx
Output: data/youtube/comments_labeled.csv
"""
import sys

import pandas as pd

sys.path.insert(0, ".")
from src.anonymizer import anonymize  # noqa: E402

df = pd.read_excel("data/youtube/annotation.xlsx", sheet_name="label")
df["label"] = df["label"].astype(str).str.strip().str.lower()
df = df[df["label"].isin(["positive", "neutral", "negative"])].copy()
df["text"] = df["text"].map(anonymize)
df[["text", "label", "video_id", "query"]].to_csv("data/youtube/comments_labeled.csv", index=False, encoding="utf-8")
print(len(df), "labelled comments:", df["label"].value_counts().to_dict())
