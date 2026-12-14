"""LAB 4 - API klastrow.

Uruchom: python app.py
Potem:   http://127.0.0.1:5004/api/clusters
"""
from flask import Flask, jsonify

from cluster import clusters, elbow, fit_articles

app = Flask(__name__)

# Model liczymy raz, przy starcie serwera
articles, vectorizer, matrix, model = fit_articles()
groups = clusters(articles, vectorizer, model)


@app.route("/api/clusters", methods=["GET"])
def api_clusters():
    return jsonify(groups)


@app.route("/api/clusters/<int:cluster_id>", methods=["GET"])
def api_cluster(cluster_id):
    group = next(
        (g for g in groups if g["cluster_id"] == cluster_id),
        None,
    )

    if group is None:
        return jsonify({"error": "nie ma takiego klastra"}), 404

    return jsonify(group)


@app.route("/api/elbow", methods=["GET"])
def api_elbow():
    return jsonify(elbow(matrix))


if __name__ == "__main__":
    app.run(debug=True, port=5004)
