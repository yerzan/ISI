"""LAB 7 - trzy sposoby przeszukiwania tych samych 40 artykulow.

1. BM25           - wlasny indeks z Lab 6 (dopasowanie slow)
2. Elasticsearch  - opcjonalnie, przez Docker Compose
3. Semantyczne    - MiniLM (embeddingi) + podobienstwo kosinusowe

Uruchom: python search.py
"""
from functools import lru_cache
import json
import os
from pathlib import Path
import sys
from urllib.error import URLError
from urllib.request import Request, urlopen

import numpy as np

# Ten sam korpus i BM25 co w Lab 6
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from lab6.search_engine import documents, search as bm25_search  # noqa: E402

MODEL_NAME = "sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2"
ELASTIC_URL = os.environ.get("ELASTIC_URL", "http://127.0.0.1:9207").rstrip("/")
INDEX = "isi_articles_v1"


# ============ Wyszukiwanie semantyczne (MiniLM) ============

@lru_cache(maxsize=1)
def semantic_index():
    """Laduje model i liczy wektory 40 dokumentow - tylko raz."""
    from sentence_transformers import SentenceTransformer

    model = SentenceTransformer(MODEL_NAME, device="cpu")
    corpus = [doc["title"] + ". " + doc["text"] for doc in documents]

    # normalize_embeddings=True -> wektory maja dlugosc 1,
    # wiec iloczyn skalarny = podobienstwo kosinusowe
    vectors = model.encode_document(corpus, normalize_embeddings=True)

    return model, vectors


def semantic_search(query, top_k=5):
    model, vectors = semantic_index()

    query_vector = model.encode_query(query, normalize_embeddings=True)
    scores = np.asarray(vectors) @ np.asarray(query_vector)

    order = np.argsort(-scores, kind="stable")[:top_k]

    return [
        {
            "id": documents[i]["id"],
            "title": documents[i]["title"],
            "snippet": documents[i]["text"],
            "category": documents[i]["source"],
            "score": round(float(scores[i]), 4),
        }
        for i in order
    ]


# ============ Elasticsearch (opcjonalny) ============

def elastic_request(method, path, payload=None, content_type="application/json"):
    if isinstance(payload, bytes):
        data = payload
    elif payload is not None:
        data = json.dumps(payload).encode()
    else:
        data = None

    req = Request(ELASTIC_URL + path, data=data, method=method,
                  headers={"Content-Type": content_type})

    with urlopen(req, timeout=5) as response:
        body = response.read()

    return json.loads(body) if body else {}


def elastic_ready():
    """Czy Elasticsearch odpowiada?"""
    try:
        elastic_request("GET", "/")
        return True
    except (URLError, TimeoutError, OSError):
        return False


@lru_cache(maxsize=1)
def elastic_index():
    """Tworzy indeks (jesli go nie ma) i wstawia 40 dokumentow."""
    if not elastic_ready():
        raise ConnectionError("Elasticsearch nie odpowiada na " + ELASTIC_URL)

    try:
        elastic_request("GET", "/" + INDEX)
    except Exception as error:
        if getattr(error, "code", None) != 404:
            raise
        elastic_request("PUT", "/" + INDEX, {"mappings": {"properties": {
            "title": {"type": "text"},
            "text": {"type": "text"},
            "source": {"type": "keyword"},
        }}})

    # Korpus jest staly (40 rekordow). Po zmianie CSV usun indeks i zrestartuj app.py.
    lines = []
    for doc in documents:
        lines.append(json.dumps(
            {"index": {"_index": INDEX, "_id": doc["id"]}}, ensure_ascii=False))
        lines.append(json.dumps(
            {"title": doc["title"], "text": doc["text"], "source": doc["source"]},
            ensure_ascii=False))

    result = elastic_request(
        "POST", "/_bulk?refresh=true",
        ("\n".join(lines) + "\n").encode(),
        "application/x-ndjson",
    )

    if result.get("errors"):
        raise RuntimeError("Elasticsearch zwrocil blad indeksowania")


def elastic_search(query, top_k=5, fuzzy=False):
    elastic_index()

    # title^2 -> trafienie w tytule liczy sie podwojnie
    match = {"query": query, "fields": ["title^2", "text"]}
    if fuzzy:
        match["fuzziness"] = "AUTO"    # tolerancja literowek

    response = elastic_request("POST", "/" + INDEX + "/_search", {
        "size": top_k,
        "query": {"multi_match": match},
    })

    return [
        {
            "id": int(hit["_id"]),
            "title": hit["_source"]["title"],
            "snippet": hit["_source"]["text"],
            "category": hit["_source"]["source"],
            "score": round(float(hit["_score"]), 4),
        }
        for hit in response["hits"]["hits"]
    ]


# ============ Porownanie ============

def compare(query, top_k=5, fuzzy=False):
    """To samo zapytanie w trzech silnikach."""
    result = {
        "query": query,
        "bm25": bm25_search(query, top_k),
        "semantic": None,
        "elastic": None,    # None = brak pomiaru (Elasticsearch wylaczony)
    }

    try:
        result["semantic"] = semantic_search(query, top_k)
    except (ImportError, OSError):
        result["semantic_error"] = (
            "Nie udalo sie zaladowac MiniLM. Zainstaluj zaleznosci z "
            "requirements.txt i sprawdz, czy model jest pobrany."
        )

    if elastic_ready():
        result["elastic"] = elastic_search(query, top_k, fuzzy)

    return result


if __name__ == "__main__":
    for query in ("procesor laptopów", "komputer przenośny"):
        print(f"\nZapytanie: {query}")
        print("  BM25:       ",
              [(r["id"], r["title"]) for r in bm25_search(query, 3)])
        print("  Semantyczne:",
              [(r["id"], r["title"]) for r in semantic_search(query, 3)])

    print("\nElasticsearch:", "gotowy" if elastic_ready() else "wylaczony")
