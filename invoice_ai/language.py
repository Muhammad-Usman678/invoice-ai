from typing import Tuple

AR_RANGE = (0x0600, 0x06FF)  # Arabic unicode block

def detect_language(text: str) -> Tuple[str, float]:
    """Simple rule-based language detector (EN/DE/AR).
    Returns (language_code, confidence).
    """
    if not text:
        return "en", 0.33

    # Arabic heuristic: presence of Arabic letters
    for ch in text:
        if AR_RANGE[0] <= ord(ch) <= AR_RANGE[1]:
            return "ar", 0.95

    t = text.lower()

    de_markers = [
        "rechnung", "mwst", "ust-id", "ust-idnr", "steuer", "datum", "summe", "mehrwertsteuer",
        "kunde", "lieferant", "artikel", "anzahl", "preis", "betrag"
    ]
    en_markers = [
        "invoice", "vat", "tax", "date", "amount", "subtotal", "total", "customer", "vendor",
        "items", "price", "qty", "quantity"
    ]

    de_score = sum(word in t for word in de_markers)
    en_score = sum(word in t for word in en_markers)

    # Umlauts presence boosts German
    for ch in "äöüß":
        if ch in t:
            de_score += 1

    if de_score > en_score + 1:
        return "de", min(0.9, 0.5 + de_score * 0.1)
    elif en_score > de_score + 1:
        return "en", min(0.9, 0.5 + en_score * 0.1)
    else:
        # Fallback: choose English with moderate confidence
        return "en", 0.6
