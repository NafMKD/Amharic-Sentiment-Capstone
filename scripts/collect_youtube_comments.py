"""Collect public Amharic YouTube comments about Ethiopian products and services.

Usage:  python scripts/collect_youtube_comments.py
Output: data/youtube/comments_collected.csv (anonymized)
Author names, channel IDs and profile links are not stored.
"""
import re
import sys
import datetime
from concurrent.futures import ThreadPoolExecutor, as_completed

import pandas as pd
import yt_dlp

sys.path.insert(0, ".")
from src.anonymizer import anonymize  # noqa: E402

QUERIES = ["ቴሌብር", "ኢትዮ ቴሌኮም", "ሳፋሪኮም ኢትዮጵያ", "ኢትዮጵያ አየር መንገድ",
           "ኤም ፔሳ", "የኢትዮጵያ ምርት", "ንግድ ባንክ ኢትዮጵያ", "የሀገር ውስጥ ምርት",
           "የኢትዮ ቴሌኮም ጥቅል ዋጋ", "የኑሮ ውድነት", "የነዳጅ ዋጋ ጭማሪ", "አዋሽ ባንክ",
           "ራይድ ታክሲ", "የስልክ ዋጋ በአዲስ አበባ", "የኢትዮጵያ ቡና", "የመኪና ዋጋ በኢትዮጵያ"]
VIDEOS_PER_QUERY = 6
MAX_COMMENTS = 120
WORKERS = 8
RAW = "data/youtube/comments_raw.csv"
PUBLIC = "data/youtube/comments_collected.csv"
ETHIOPIC = re.compile(r"[\u1200-\u137F]")


def video_ids(query, n):
    with yt_dlp.YoutubeDL({"quiet": True, "extract_flat": True}) as ydl:
        res = ydl.extract_info(f"ytsearch{n}:{query}", download=False)
    return [e["id"] for e in res.get("entries", []) if e]


def comments(vid):
    opts = {"quiet": True, "skip_download": True, "getcomments": True,
            "extractor_args": {"youtube": {"max_comments": [str(MAX_COMMENTS)]}}}
    with yt_dlp.YoutubeDL(opts) as ydl:
        info = ydl.extract_info(f"https://www.youtube.com/watch?v={vid}", download=False)
    return info.get("title", ""), [c.get("text", "") for c in info.get("comments") or []]


def is_amharic(text):
    letters = [ch for ch in text if ch.isalpha()]
    return bool(letters) and sum(bool(ETHIOPIC.match(c)) for c in letters) / len(letters) >= 0.5


def collect(query, vid, today):
    title, texts = comments(vid)
    rows = []
    for t in texts:
        t = " ".join(t.split())
        if is_amharic(t) and 3 <= len(t.split()) <= 60:
            rows.append({"text": t, "query": query, "video_id": vid, "video_title": title, "collected_on": today})
    return rows


def save(rows):
    df = pd.DataFrame(rows).drop_duplicates("text").reset_index(drop=True)
    df.to_csv(RAW, index=False, encoding="utf-8")
    return len(df)


def main():
    today, rows, seen = datetime.date.today().isoformat(), [], set()
    try:
        old = pd.read_csv(RAW)
        rows, seen = old.to_dict("records"), set(old["video_id"])
    except FileNotFoundError:
        pass
    with ThreadPoolExecutor(WORKERS) as pool:
        ids = {q: pool.submit(video_ids, q, VIDEOS_PER_QUERY) for q in QUERIES}
        jobs = {}
        for q, f in ids.items():
            for vid in f.result():
                if vid not in seen:
                    seen.add(vid)
                    jobs[pool.submit(collect, q, vid, today)] = vid
        for f in as_completed(jobs):
            try:
                rows += f.result()
            except Exception as e:
                print("skipped", jobs[f], type(e).__name__)
            print(f"{jobs[f]}: {save(rows)} comments")
    pub = pd.read_csv(RAW)
    pub["text"], pub["video_title"] = pub["text"].map(anonymize), pub["video_title"].map(anonymize)
    pub.to_csv(PUBLIC, index=False, encoding="utf-8")
    print("saved", len(pub), "comments")


if __name__ == "__main__":
    main()
