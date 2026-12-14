"""LAB 7 - API porownania trzech silnikow wyszukiwania.

Uruchom: python app.py
Potem:   http://127.0.0.1:5007/api/compare?q=komputer%20przenośny

Pierwsze zapytanie laduje model MiniLM (przy pierwszym uruchomieniu
pobiera ok. 470 MB), wiec moze potrwac.
"""
from flask import Flask, jsonify, request

from search import compare, elastic_ready

app = Flask(__name__)


@app.route("/api/status", methods=["GET"])
def api_status():
    return jsonify({
        "elastic": elastic_ready(),
        "semantic": "model ladowany przy pierwszym zapytaniu",
    })


@app.route("/api/compare", methods=["GET"])
def api_compare():
    query = request.args.get("q", "").strip()

    if not query or len(query) > 200:
        return jsonify({"error": "q musi miec od 1 do 200 znakow"}), 400

    try:
        top_k = int(request.args.get("top_k", "5"))
    except ValueError:
        return jsonify({"error": "top_k musi byc liczba"}), 400

    if not 1 <= top_k <= 10:
        return jsonify({"error": "top_k musi byc od 1 do 10"}), 400

    fuzzy = request.args.get("fuzzy", "0")

    if fuzzy not in ("0", "1"):
        return jsonify({"error": "fuzzy musi byc 0 albo 1"}), 400

    try:
        return jsonify(compare(query, top_k, fuzzy == "1"))
    except ConnectionError as error:
        return jsonify({"error": str(error)}), 503


if __name__ == "__main__":
    app.run(debug=True, port=5007)
