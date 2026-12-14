"""LAB 5 - API porownania metod grupowania.

Uruchom: python app.py
Potem:   http://127.0.0.1:5005/api/compare
"""
from flask import Flask, jsonify, request

from compare import EPS, MIN_SAMPLES, articles, assign_near_core, compare, dbscan

app = Flask(__name__)


@app.route("/api/compare", methods=["GET"])
def api_compare():
    return jsonify({
        "eps": EPS,
        "min_samples": MIN_SAMPLES,
        "results": compare(),
    })


@app.route("/api/noise", methods=["GET"])
def api_noise():
    noise = [
        {"id": int(article["id"]), "title": article["title"]}
        for article, label in zip(articles, dbscan.labels_)
        if label == -1
    ]

    return jsonify(noise)


@app.route("/api/cluster/assign", methods=["POST"])
def api_assign():
    body = request.get_json(silent=True)
    text = body.get("text", "") if isinstance(body, dict) else ""

    if not isinstance(text, str) or not text.strip():
        return jsonify({"error": "podaj niepusty tekst w polu text"}), 400

    if len(text) > 4000:
        return jsonify({
            "error": "tekst jest za dlugi (maks. 4000 znakow)"
        }), 413

    return jsonify(assign_near_core(text))


if __name__ == "__main__":
    app.run(debug=True, port=5005)
