# Amharic Social-Media Sentiment Analysis: TF-IDF vs. BERT, with an Ethical Audit

**Course:** ArIn7017 Natural Language Processing, Capstone Project 6 · **Language:** Amharic · **Data source type:** Mixed (public + self-collected)

This project classifies Amharic social-media text as **positive**, **neutral** or **negative**. It compares a traditional model (TF-IDF + Logistic Regression) with a fine-tuned Transformer (BERT-small-Amharic). It also audits both models for privacy risks and for bias across Ethiopian regional and ethnic groups, and tests mitigation strategies.

## Repository structure

| Path | Description |
|---|---|
| `Amharic_Sentiment_Capstone.ipynb` | Main notebook: data, privacy audit, preprocessing, models, evaluation, bias audit, mitigation, demo |
| `src/preprocess.py` | Amharic cleaning and homophone normalisation |
| `src/anonymizer.py` | Personal-data detection and masking |
| `scripts/collect_youtube_comments.py` | YouTube comment collection |
| `scripts/prepare_annotation.py` | Annotation spreadsheet generation |
| `scripts/finalize_labels.py` | Conversion of annotations to the labelled dataset |
| `app.py` | Gradio demo |
| `data/afrisenti/` | AfriSenti-Amharic splits: `train.tsv`, `dev.tsv`, `test.tsv` |
| `data/youtube/comments_collected.csv` | All collected YouTube comments (anonymized) |
| `data/youtube/annotation.xlsx` | Annotation spreadsheet with guidelines |
| `data/youtube/comments_labeled.csv` | Final labelled YouTube dataset |
| `models/` | Trained TF-IDF model and fine-tuned BERT model |
| `results/` | `metrics.json` and figures |

The report and presentation slides are submitted separately.

## Setup and reproduction

**Google Colab (recommended)**
1. Open the notebook in Colab.
2. Select **Runtime → Change runtime type → T4 GPU**.
3. Select **Runtime → Run all**. The first cell clones this repository and installs the missing packages. If cloning is not possible, it asks for a zip of this repository (`Amharic-Sentiment-Capstone.zip`).

**Local**
```bash
git clone https://github.com/NafMKD/Amharic-Sentiment-Capstone.git
cd Amharic-Sentiment-Capstone
pip install -r requirements.txt
jupyter notebook Amharic_Sentiment_Capstone.ipynb
python app.py
```

Random seeds are fixed to 42. All reported numbers are written to `results/metrics.json`.

**Rebuilding the self-collected dataset**
```bash
python scripts/collect_youtube_comments.py
python scripts/prepare_annotation.py 650
python scripts/finalize_labels.py
```
Run `finalize_labels.py` after the spreadsheet has been annotated.

## Data Source

| Dataset | Type | Samples | Share |
|---|---|---|---|
| AfriSenti-Amharic | Publicly available | 9,480 | 93.6% |
| YouTube comments | Self-collected | 650 labelled (771 collected) | 6.4% |

### 1. AfriSenti-Amharic (publicly available)
- **Source:** AfriSenti-SemEval 2023 Shared Task 12. Repository: https://github.com/afrisenti-semeval/afrisent-semeval-2023 (`data/amh/`). Also on Hugging Face: `shmuhammad/AfriSenti-twitter-sentiment`.
- **License:** Creative Commons Attribution 4.0 International (CC BY 4.0).
- **Content:** Amharic tweets annotated by native speakers. Official splits: train 5,984, dev 1,497, test 1,999.
- **Download:** `https://raw.githubusercontent.com/afrisenti-semeval/afrisent-semeval-2023/main/data/amh/{train,dev,test}.tsv`, saved unchanged as `data/afrisenti/{train,dev,test}.tsv`.
- **Citation:** S. H. Muhammad *et al.*, "AfriSenti: A Twitter Sentiment Analysis Benchmark for African Languages," in *Proc. EMNLP*, 2023, pp. 13968–13981.

### 2. YouTube comments (self-collected)
- **Collection method:**
  - `scripts/collect_youtube_comments.py` uses `yt-dlp` to search YouTube with 16 Amharic queries about Ethiopian products and services (telebirr, Ethio Telecom, Safaricom, Ethiopian Airlines, M-Pesa, Commercial Bank of Ethiopia, Awash Bank, Ride, fuel prices, cost of living, phone and car prices, Ethiopian coffee, local products).
  - It keeps public comments with at least 50% Ethiopic characters and 3–60 words.
- **Collection date:** 22 December 2026.
- **Volume:** 771 unique comments from 57 videos (`data/youtube/comments_collected.csv`).
- **Annotation:**
  - 650 randomly sampled comments were annotated by the author, a native Amharic speaker, following the guidelines in `data/youtube/annotation.xlsx`.
  - Labels were pre-filled by a TF-IDF baseline trained on AfriSenti, then every comment was manually reviewed and corrected (13 labels changed).
  - Final distribution: 323 neutral, 169 positive, 158 negative (`data/youtube/comments_labeled.csv`).
- **Consent and privacy:**
  - Only publicly posted comments were collected, for non-commercial academic research. Individual authors were not contacted.
  - Author names, channel IDs and profile links were not stored.
  - All published text is anonymized with `src/anonymizer.py`; the raw file is not published.
  - Data will be removed on request.

## Models

| Model | Description |
|---|---|
| TF-IDF + Logistic Regression | Word 1–2-grams and character 2–5-grams, class-balanced Logistic Regression (`models/tfidf_lr.joblib`) |
| BERT-small-Amharic | `rasyosef/bert-small-amharic` (27.8M parameters) fine-tuned for 4 epochs (`models/bert-small-amharic-sentiment/`, float16) |

## Ethical audit

- **Privacy:** every text is scanned for phone numbers, emails, URLs, usernames and names; all matches are masked before training.
- **Bias:** macro-F1 is compared across platforms, text lengths and scripts, and a counterfactual test measures prediction changes when only a regional or ethnic group name changes.
- **Mitigation:** class weighting, SMOTE and in-domain data are tested; counterfactual data augmentation, an NER-based anonymizer and differential privacy are proposed.

## License

Code: MIT. AfriSenti data: CC BY 4.0. Collected comments are provided for academic research only.
