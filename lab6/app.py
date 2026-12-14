"""LAB 6 - API wyszukiwarki BM25.

Uruchom: python app.py
Potem:   http://127.0.0.1:5006/
"""
from flask import Flask, jsonify, request, send_from_directory

from search_engine import documents, index, search, suggest

app = Flask(__name__)


@app.route("/", methods=["GET"])
def home():
    # Prosty klient API (formularz + podswietlanie trafien)
    return send_from_directory(app.root_path, "index.html")


@app.route("/api/search", methods=["GET"])
def api_search():
    query = request.args.get("q", "").strip()
    top_k_raw = request.args.get("top_k", "10")
    category = request.args.get("category", "").strip()
    categories = {doc["source"] for doc in documents}

    if not query or len(query) > 200:
        return jsonify({"error": "q musi miec od 1 do 200 znakow"}), 400

    if not top_k_raw.isdecimal() or not 1 <= int(top_k_raw) <= 20:
        return jsonify({"error": "top_k musi byc od 1 do 20"}), 400

    top_k = int(top_k_raw)

    if category:
        # Wielkosc liter w nazwie dzialu nie ma znaczenia
        category = next(
            (name for name in categories if name.casefold() == category.casefold()),
            None,
        )

        if category is None:
            return jsonify({
                "error": "nieznana kategoria",
                "categories": sorted(categories),
            }), 400

    results = search(query, top_k, category or None)

    return jsonify({
        "query": query,
        "count": len(results),
        "results": results,
        "suggestions": suggest(query),
    })


@app.route("/api/index/<term>", methods=["GET"])
def api_index(term):
    posting = index.get(term.casefold(), {})

    return jsonify({
        "term": term,
        "postings": posting,
        "document_frequency": len(posting),
    })


if __name__ == "__main__":
    app.run(debug=True, port=5006)
