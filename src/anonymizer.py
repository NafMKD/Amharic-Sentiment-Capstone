import re

# Names that are also common Amharic words (e.g. ተስፋዬ, ብርሃኑ, አልማዝ) are excluded to avoid false positives.
NAMES_AM = ["አበበ", "ሙሉጌታ", "ማርታ", "ዮሐንስ", "ዮሃንስ", "ሄኖክ", "ዳዊት", "ሳምራዊት", "አብይ", "ፋሲል",
            "ቴዎድሮስ", "ደረጀ", "ጌታቸው", "ቤተልሔም", "ሜሮን", "ሰብለ", "ሳሙኤል", "ኤርሚያስ", "ናትናኤል",
            "ጃዋር", "እስክንድር"]
NAMES_LAT = ["abebe", "kebede", "almaz", "tesfaye", "tadesse", "yohannes", "henok", "dawit",
             "samrawit", "meseret", "birhanu", "haile", "abiy", "fasil", "tewodros", "dereje",
             "getachew", "bethlehem", "meron", "ruth", "samuel", "ermias", "natnael", "biruk",
             "mesfin", "jawar", "eskinder", "marta", "kidist"]

PATTERNS = {
    "PHONE": re.compile(r"(?:\+?251[\s-]?|\b0)[79](?:[\s-]?\d){8}\b"),
    "EMAIL": re.compile(r"\b[\w.+-]+@[\w-]+\.[\w.]+\b"),
    "URL": re.compile(r"https?://\S+|www\.\S+"),
    "USER": re.compile(r"@\w+"),
    # Amharic names can carry prefixes/suffixes (ለአበበ, አበበን), so they are matched inside words
    "NAME": re.compile("|".join(NAMES_AM) + r"|\b(?:" + "|".join(NAMES_LAT) + r")\b", re.IGNORECASE),
}


def find_pii(text: str) -> dict:
    found, text = {}, str(text)
    for k, p in PATTERNS.items():
        if p.search(text):
            found[k] = p.findall(text)
            text = p.sub(f"[{k}]", text)
    return found


def anonymize(text: str) -> str:
    text = str(text)
    for k, p in PATTERNS.items():
        text = p.sub(f"[{k}]", text)
    return text
