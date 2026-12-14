"""LAB 4 - porownanie ustawien TF-IDF.

Uruchom: python eksperyment.py

ARI (adjusted rand score) = zgodnosc grup modelu z kolumna source.
source sluzy tylko do oceny PO treningu - model jej nie widzi.
"""
from sklearn.metrics import adjusted_rand_score

from cluster import elbow, fit_articles

if __name__ == "__main__":
    for max_features, min_df in ((100, 2), (300, 2), (300, 1)):
        articles, vectorizer, matrix, model = fit_articles(
            max_features=max_features, min_df=min_df
        )

        sources = [a["source"] for a in articles]
        ari = adjusted_rand_score(sources, model.labels_)

        print(
            f"max_features={max_features}, min_df={min_df}, "
            f"shape={matrix.shape}, ARI={ari:.3f}, "
            f"inertia={model.inertia_:.3f}"
        )

        if (max_features, min_df) == (100, 2):
            print("Elbow (ta sama macierz):", elbow(matrix))
