import re

# Homophone letter series mapped to one canonical series: ሐ/ኀ -> ሀ, ሠ -> ሰ, ዐ -> አ, ፀ -> ጸ
_SERIES = [(0x1210, 0x1200), (0x1280, 0x1200), (0x1220, 0x1230), (0x12D0, 0x12A0), (0x1340, 0x1338)]
_HOMOPHONES = {chr(v + i): chr(c + i) for v, c in _SERIES for i in range(7)}

URL = re.compile(r"https?://\S+|www\.\S+")
MENTION = re.compile(r"@\w+")
PUNCT = re.compile(r"[\u1361-\u1368!-/:-@\[-`{-~]+")


def normalize(text: str) -> str:
    return "".join(_HOMOPHONES.get(ch, ch) for ch in text)


def clean(text: str) -> str:
    text = URL.sub(" ", str(text))
    text = MENTION.sub(" ", text)
    text = normalize(text.lower())
    text = PUNCT.sub(" ", text)
    return " ".join(text.split())


def tokenize(text: str) -> list[str]:
    return clean(text).split()
