"""LAB 8 - API klasyfikatora: spam i sentyment.

Uruchom: python app.py
Potem:   http://127.0.0.1:5008/api/metrics
"""
from flask import Flask, jsonify, request

from classifier import FILES, classify, reports

app = Flask(__name__)


@app.route("/api/metrics", methods=["GET"])
def api_metrics():
    return jsonify(reports)


@app.route("/api/classify/<task>", methods=["POST"])
def api_classify(task):
    # Dwie kolejki: /api/classify/spam i /api/classify/sentiment
    if task not in FILES:
        return jsonify({
            "error": "nieznane zadanie",
            "tasks": sorted(FILES),
        }), 404

    body = request.get_json(silent=True)
    text = body.get("text", "") if isinstance(body, dict) else ""

    if not isinstance(text, str) or not text.strip():
        return jsonify({"error": "podaj niepusty tekst w polu text"}), 400

    if len(text) > 4000:
        return jsonify({
            "error": "tekst jest za dlugi (maks. 4000 znakow)"
        }), 413

    return jsonify(classify(task, text))


if __name__ == "__main__":
    app.run(debug=True, port=5008)
