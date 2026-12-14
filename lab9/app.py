"""LAB 9 - API porownania trzech modeli na opiniach.

Uruchom: python app.py
Potem:   http://127.0.0.1:5009/api/metrics

Pierwszy raport laduje model MiniLM (ten sam co w Lab 7).
"""
from flask import Flask, jsonify, request

from compare import experiment, predict

app = Flask(__name__)


@app.route("/api/metrics", methods=["GET"])
def api_metrics():
    return jsonify({
        "labels": ["negative", "neutral", "positive"],
        "reports": experiment()["reports"],
        "note": "54 sztuczne opinie; powtarzalne koncowki usuniete; test 14 tekstow",
    })


@app.route("/api/predict", methods=["POST"])
def api_predict():
    body = request.get_json(silent=True)
    text = body.get("text", "") if isinstance(body, dict) else ""

    if not isinstance(text, str) or not text.strip():
        return jsonify({"error": "podaj niepusty tekst w polu text"}), 400

    if len(text) > 4000:
        return jsonify({
            "error": "tekst jest za dlugi (maks. 4000 znakow)"
        }), 413

    return jsonify({"text": text, "predictions": predict(text)})


if __name__ == "__main__":
    app.run(debug=True, port=5009)
