"""Create the annotation spreadsheet for the collected YouTube comments.

The label column is pre-filled by a TF-IDF baseline trained on AfriSenti; every row is then
reviewed and corrected manually by the annotator using the dropdown.

Usage:  python scripts/prepare_annotation.py [N]
Output: data/youtube/annotation.xlsx
"""
import sys

import pandas as pd
from openpyxl import Workbook
from openpyxl.styles import Alignment, Font
from openpyxl.worksheet.datavalidation import DataValidation
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import make_pipeline

sys.path.insert(0, ".")
from src.preprocess import clean  # noqa: E402

N = int(sys.argv[1]) if len(sys.argv) > 1 else 650
OUT = "data/youtube/annotation.xlsx"
GUIDELINES = [
    "Annotation guidelines (Amharic sentiment, 3 classes)",
    "positive: praise, satisfaction, thanks, support or happiness",
    "negative: complaint, anger, insult, disappointment or critical sarcasm",
    "neutral: questions, facts, information, greetings, mixed or unclear feeling",
    "drop: spam, advertisements, non-Amharic or unreadable text",
    "Label the writer's feeling, not the topic.",
]

train = pd.read_csv("data/afrisenti/train.tsv", sep="\t")
baseline = make_pipeline(TfidfVectorizer(preprocessor=clean, analyzer="char_wb", ngram_range=(2, 5), min_df=2),
                         LogisticRegression(max_iter=2000, class_weight="balanced"))
baseline.fit(train["tweet"], train["label"])

comments = pd.read_csv("data/youtube/comments_collected.csv")
sample = comments.sample(n=min(N, len(comments)), random_state=42).reset_index(drop=True)
sample["label"] = baseline.predict(sample["text"])

wb = Workbook()
ws = wb.active
ws.title = "label"
ws.append(["id", "text", "label", "video_id", "query"])
for i, r in sample.iterrows():
    ws.append([i, r["text"], r["label"], r["video_id"], r["query"]])
dv = DataValidation(type="list", formula1='"positive,neutral,negative,drop"')
ws.add_data_validation(dv)
dv.add(f"C2:C{len(sample) + 1}")
ws.column_dimensions["B"].width = 90
ws.column_dimensions["C"].width = 14
for cell in ws["B"]:
    cell.alignment = Alignment(wrap_text=True, vertical="top")
    cell.font = Font(name="Nyala", size=13)
ws.freeze_panes = "A2"

gs = wb.create_sheet("guidelines")
for line in GUIDELINES:
    gs.append([line])
gs.column_dimensions["A"].width = 90
wb.save(OUT)
print("saved", OUT, len(sample), "rows")
