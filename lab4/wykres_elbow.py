"""LAB 4 - wykres lokcia: k -> inercja.

Uruchom: python wykres_elbow.py  (zapisuje elbow.png)
"""
import matplotlib

matplotlib.use("Agg")  # zapis do pliku, bez okna
import matplotlib.pyplot as plt

from cluster import elbow, fit_articles

WYBRANE_K = 5

if __name__ == "__main__":
    articles, vectorizer, matrix, model = fit_articles()
    data = elbow(matrix)

    ks = [row["k"] for row in data]
    inertias = [row["inertia"] for row in data]

    plt.plot(ks, inertias, marker="o")
    plt.axvline(WYBRANE_K, linestyle="--", color="red",
                label=f"wybrane k = {WYBRANE_K}")
    plt.xlabel("k (liczba klastrow)")
    plt.ylabel("inercja")
    plt.title("Wykres lokcia - 40 artykulow, 100 cech TF-IDF")
    plt.legend()
    plt.savefig("elbow.png", dpi=120)

    print("Zapisano elbow.png")
