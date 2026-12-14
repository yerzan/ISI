"""LAB 5 - K-Means, DBSCAN i Agglomerative na tych samych wektorach TF-IDF.

Uruchom: python compare.py
"""
from pathlib import Path
import sys
from time import perf_counter

from sklearn.cluster import AgglomerativeClustering, DBSCAN, KMeans
from sklearn.metrics import silhouette_score
from sklearn.metrics.pairwise import cosine_distances

# Artykuly i TF-IDF bierzemy z Lab 4
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from lab4.cluster import fit_articles  # noqa: E402

# Zmieniaj po jednej wartosci i uruchamiaj skrypt ponownie
EPS = 0.74
MIN_SAMPLES = 3

articles, vectorizer, matrix, kmeans = fit_articles()

# metric="cosine" -> eps jest progiem odleglosci kosinusowej
dbscan = DBSCAN(eps=EPS, min_samples=MIN_SAMPLES, metric="cosine").fit(matrix)


def summary(name, labels, elapsed=None):
    """Liczba grup, szum (-1) i silhouette dla jednego algorytmu."""
    kept = labels != -1          # teksty, ktore nie sa szumem
    groups = set(labels[kept])

    score = None
    if 1 < len(groups) < sum(kept):
        score = round(float(
            silhouette_score(matrix[kept], labels[kept], metric="cosine")
        ), 3)

    return {
        "algorithm": name,
        "clusters": len(groups),
        "noise": int((~kept).sum()),
        "scored_articles": int(kept.sum()),
        "silhouette_cosine": score,
        "elapsed_ms": round(elapsed * 1000, 1) if elapsed is not None else None,
    }


def compare():
    """Trzy metody na tej samej macierzy."""
    models = (
        ("K-Means",
         KMeans(n_clusters=5, n_init=20, random_state=42),
         matrix),
        ("DBSCAN",
         DBSCAN(eps=EPS, min_samples=MIN_SAMPLES, metric="cosine"),
         matrix),
        ("Agglomerative",
         AgglomerativeClustering(n_clusters=5, metric="cosine", linkage="average"),
         matrix.toarray()),
    )

    results = []
    for name, model, data in models:
        start = perf_counter()
        labels = model.fit_predict(data)
        results.append(summary(name, labels, perf_counter() - start))

    return results


def assign_near_core(text):
    """DBSCAN nie ma predict(): nowy tekst przypisujemy do najblizszego rdzenia."""
    sample = vectorizer.transform([text])

    # Brak znanych slow albo brak rdzeni -> szum
    if sample.nnz == 0 or len(dbscan.core_sample_indices_) == 0:
        return {
            "cluster_id": -1,
            "noise": True,
            "distance_to_core": None,
            "rule": "nearest_core_within_eps",
            "reason": "out_of_vocabulary" if sample.nnz == 0 else "no_core_points",
        }

    distances = cosine_distances(sample, dbscan.components_)[0]
    nearest = int(distances.argmin())
    distance = float(distances[nearest])

    # Jesli najblizszy rdzen miesci sie w eps -> jego grupa, inaczej szum
    if distance <= EPS:
        cluster_id = int(dbscan.labels_[dbscan.core_sample_indices_[nearest]])
    else:
        cluster_id = -1

    return {
        "cluster_id": cluster_id,
        "noise": cluster_id == -1,
        "distance_to_core": round(distance, 3),
        "rule": "nearest_core_within_eps",
    }


if __name__ == "__main__":
    print(f"EPS = {EPS}, MIN_SAMPLES = {MIN_SAMPLES}")

    for row in compare():
        print(row)

    print("\nArtykuly oznaczone jako szum:")
    for article, label in zip(articles, dbscan.labels_):
        if label == -1:
            print(" ", article["title"])

    print()
    print(assign_near_core("Nowa technologia urządzenia i aplikacja dla użytkowników"))
    print(assign_near_core("kalafior"))
