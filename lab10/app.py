"""LAB 10 - integracja: cztery moduly za jednym interfejsem i jednym API.

Ten plik NIE liczy modeli. Importuje gotowe funkcje z wczesniejszych labow,
sprawdza parametry i zamienia wynik na JSON.

Uruchom: python app.py
Potem:   http://127.0.0.1:5010/
"""
from pathlib import Path
import sys

from flask import Flask, jsonify, request, send_from_directory

# Katalog glowny repo: recommender.py (Lab 2 i 3) oraz foldery lab6, lab8
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from recommender import df as movies                        # noqa: E402  Lab 2
from recommender import recommend as by_content              # noqa: E402  Lab 2
from recommender import ratings_matrix as ratings            # noqa: E402  Lab 3
from recommender import recommend_collaborative as by_user   # noqa: E402  Lab 3
from lab6.search_engine import documents, search             # noqa: E402  Lab 6
from lab8.classifier import classify                         # noqa: E402  Lab 8

app = Flask(__name__)

CATEGORIES = sorted({doc["source"] for doc in documents})


@app.route("/", methods=["GET"])
def home():
    # Jeden interfejs: cztery formularze
    return send_from_directory(app.root_path, "index.html")


@app.route("/api/health", methods=["GET"])
def health():
    return jsonify({
        "status": "ok",
        "movies": len(movies),
        "users": len(ratings),
        "articles": len(documents),
        "services": ["content", "collaborative", "search", "feedback"],
    })


@app.route("/api/catalog", methods=["GET"])
def catalog():
    return jsonify({
        "movies": sorted(movies["title"].tolist()),
        "users": sorted(ratings.index.tolist()),
        "categories": CATEGORIES,
    })


def read_top_n():
    """Zwraca top_n (1-10) albo None, gdy parametr jest bledny."""
    try:
        count = int(request.args.get("top_n", "5"))
    except ValueError:
        return None

    return count if 1 <= count <= 10 else None


# ============ Lab 2: film podobny do filmu (TF-IDF) ============
@app.route("/api/recommend/content", methods=["GET"])
def content_recommend():
    title = request.args.get("title", "").strip()
    count = read_top_n()

    if not title or count is None:
        return jsonify({"error": "podaj title i top_n od 1 do 10"}), 400

    result = by_content(title, top_n=count)

    if result is None:
        return jsonify({"error": "nie znam takiego filmu"}), 404

    return jsonify({"query": title, "results": result})


# ============ Lab 3: film dla uzytkownika (oceny) ============
@app.route("/api/recommend/collaborative", methods=["GET"])
def collaborative_recommend():
    user = request.args.get("user", "").strip()
    count = read_top_n()

    if not user or count is None:
        return jsonify({"error": "podaj user i top_n od 1 do 10"}), 400

    result = by_user(user, top_n=count)

    if result is None:
        return jsonify({"error": "nie znam takiego uzytkownika"}), 404

    return jsonify({"query": user, "results": result})


# ============ Lab 6: artykul z archiwum (BM25) ============
@app.route("/api/search", methods=["GET"])
def api_search():
    query = request.args.get("q", "").strip()
    count = read_top_n()

    if not query or len(query) > 200 or count is None:
        return jsonify({
            "error": "podaj q (1-200 znakow) i top_n od 1 do 10"
        }), 400

    # Wlasna zmiana (Lab 10): filtr dzialu artykulu
    category = request.args.get("category", "").strip()

    if category and category not in CATEGORIES:
        return jsonify({
            "error": "nieznany dzial",
            "categories": CATEGORIES,
        }), 400

    results = search(query, count, category or None)

    return jsonify({
        "query": query,
        "category": category or None,
        "results": results,
    })


# ============ Lab 8: opinia klienta (klasyfikacja) ============
@app.route("/api/feedback", methods=["POST"])
def feedback():
    body = request.get_json(silent=True)    # zly JSON -> None
    text = body.get("text", "") if isinstance(body, dict) else ""

    if not isinstance(text, str) or not text.strip():
        return jsonify({"error": "podaj niepusty tekst w polu text"}), 400

    if len(text) > 4000:
        return jsonify({
            "error": "tekst jest za dlugi (maks. 4000 znakow)"
        }), 413

    return jsonify(classify("sentiment", text))


if __name__ == "__main__":
    app.run(debug=True, port=5010)
