"""LAB 4 - K-Means: polskie artykuly -> TF-IDF -> K-Means.

Uruchom: python cluster.py
"""
import csv
from pathlib import Path

from sklearn.cluster import KMeans
from sklearn.feature_extraction.text import TfidfVectorizer

DATA = Path(__file__).with_name("articles.csv")

# Polskie slowa pomijane (stop words) - stop_words="english" tu nie pomoze
STOP = ["i", "w", "na", "do", "z", "o", "po", "dla", "oraz", "nad",
        "przed", "że", "się", "jest", "ma", "są"]


def load_articles():
    """Wczytuje 40 artykulow: id, title, text, source."""
    with DATA.open(encoding="utf-8", newline="") as file:
        return list(csv.DictReader(file))


def fit_articles(k=5, max_features=100, min_df=2):
    """Krok 2 i 3: tekst -> TF-IDF -> K-Means.

    Kolumna source NIE trafia do modelu - sluzy tylko do kontroli wyniku.
    """
    articles = load_articles()

    # Krok 2: tekst zamieniamy na liczby (tytul + tresc)
    vectorizer = TfidfVectorizer(
        stop_words=STOP, max_features=max_features, min_df=min_df
    )
    matrix = vectorizer.fit_transform(
        [f"{a['title']} {a['text']}" for a in articles]
    )

    # Krok 3: model. n_init=20 -> 20 startow, zostaje najlepszy.
    # random_state=42 -> wynik da sie powtorzyc.
    model = KMeans(n_clusters=k, n_init=20, random_state=42).fit(matrix)

    return articles, vectorizer, matrix, model


def clusters(articles, vectorizer, model):
    """Dla kazdego klastra: 6 slow centroidu i lista artykulow."""
    words = vectorizer.get_feature_names_out()
    result = []

    for cluster_id in range(model.n_clusters):
        center = model.cluster_centers_[cluster_id]

        # 6 najwiekszych wag centroidu = slowa opisujace grupe
        keywords = [words[i] for i in center.argsort()[-6:][::-1]]

        docs = [
            {"id": int(a["id"]), "title": a["title"], "text": a["text"]}
            for a, label in zip(articles, model.labels_)
            if label == cluster_id
        ]

        result.append({
            "cluster_id": cluster_id,
            "keywords": keywords,
            "articles": docs,
            "count": len(docs),
        })

    return result


def elbow(matrix):
    """Inercja dla k = 2..8 (dane do wykresu lokcia)."""
    result = []

    for k in range(2, 9):
        model = KMeans(n_clusters=k, n_init=10, random_state=42).fit(matrix)
        result.append({"k": k, "inertia": round(float(model.inertia_), 3)})

    return result


if __name__ == "__main__":
    articles, vectorizer, matrix, model = fit_articles()

    print("Wymiary macierzy TF-IDF:", matrix.shape)
    print("Liczba roznych wartosci source:",
          len({a["source"] for a in articles}))

    print("\nKlastry (numer, liczba artykulow, slowa centroidu):")
    for group in clusters(articles, vectorizer, model):
        print(group["cluster_id"], group["count"],
              ", ".join(group["keywords"]))

    print("\nElbow:")
    for row in elbow(matrix):
        print(row)
