"""LAB 6 - odwrocony indeks i BM25 na archiwum 40 artykulow z Lab 4.

Uruchom: python search_engine.py
"""
from collections import Counter, defaultdict
import csv
from difflib import get_close_matches
from math import log
from pathlib import Path
import re

DATA = Path(__file__).resolve().parents[1] / "lab4" / "articles.csv"

STOP = {"i", "w", "na", "do", "z", "o", "po", "dla", "oraz", "nad",
        "przed", "że", "się", "jest", "ma", "są"}

# Parametry BM25 (wartosci domyslne z Lucene)
K1 = 1.2    # nasycenie czestosci slowa
B = 0.75    # sila kary za dlugosc dokumentu


def tokenize(text):
    """Male litery, same litery i cyfry, bez stop words i tokenow 1-znakowych."""
    words = re.findall(r"[^\W_]+", text.lower(), flags=re.UNICODE)
    return [word for word in words if len(word) > 1 and word not in STOP]


# Wczytanie dokumentow
with DATA.open(encoding="utf-8", newline="") as file:
    documents = [{**row, "id": int(row["id"])} for row in csv.DictReader(file)]

by_id = {doc["id"]: doc for doc in documents}

# Krok 1: odwrocony indeks: slowo -> {id dokumentu: tf}
index = defaultdict(dict)
lengths = {}    # dlugosc dokumentu w tokenach

for doc in documents:
    counts = Counter(tokenize(doc["title"] + " " + doc["text"]))
    lengths[doc["id"]] = sum(counts.values())

    for term, frequency in counts.items():
        index[term][doc["id"]] = frequency

AVGDL = sum(lengths.values()) / len(documents)    # srednia dlugosc dokumentu


def bm25(term, doc_id):
    """Krok 2: wklad jednego slowa w wynik dokumentu."""
    posting = index.get(term, {})
    tf = posting.get(doc_id, 0)     # ile razy slowo jest w tym dokumencie

    if not tf:
        return 0.0

    n = len(documents)
    df = len(posting)               # w ilu dokumentach jest slowo

    idf = log(1 + (n - df + 0.5) / (df + 0.5))
    norm = K1 * (1 - B + B * lengths[doc_id] / AVGDL)

    return idf * tf * (K1 + 1) / (tf + norm)


def search(query, top_k=10, category=None):
    """Ranking dokumentow: malejaco po BM25, przy remisie mniejsze id pierwsze."""
    if type(top_k) is not int or top_k < 1:
        raise ValueError("top_k musi byc dodatnia liczba calkowita")

    terms = set(tokenize(query))    # slowo powtorzone w zapytaniu liczymy raz

    # Kandydaci: dokumenty z list wystapien slow zapytania
    candidates = set()
    for term in terms:
        candidates.update(index.get(term, {}))

    results = []
    for doc_id in candidates:
        doc = by_id[doc_id]

        # Filtr dzialu (kategorii)
        if category and doc["source"].casefold() != category.casefold():
            continue

        score = sum(bm25(term, doc_id) for term in terms)

        results.append({
            "id": doc_id,
            "title": doc["title"],
            "snippet": doc["text"],
            "category": doc["source"],
            "score": score,
        })

    results.sort(key=lambda item: (-item["score"], item["id"]))
    results = results[:top_k]

    # Zaokraglamy dopiero na koncu, po sortowaniu
    for result in results:
        result["score"] = round(result["score"], 4)

    return results


def suggest(query):
    """Podpowiedz dla slowa, ktorego nie ma w indeksie (np. literowka)."""
    matches = {}

    for term in tokenize(query):
        if term not in index:
            close = get_close_matches(term, index.keys(), n=1, cutoff=0.72)
            if close:
                matches[term] = close[0]

    return matches


if __name__ == "__main__":
    print(f"{len(documents)} dokumentow, {len(index)} hasel, "
          f"srednia dlugosc {AVGDL:.1f} tokenow")

    print("\nindex['technologia']:", index.get("technologia", {}))
    print("index['procesor']:", index.get("procesor", {}))

    for query in ("procesor", "procesor laptopów", "technologia urządzenia"):
        print(f"\nZapytanie: {query}")
        for result in search(query, top_k=5):
            print(f"  {result['score']:.3f}  [{result['id']}] {result['title']}")

    print("\nprocezor:", search("procezor"), "podpowiedz:", suggest("procezor"))
