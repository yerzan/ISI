"""LAB 7 - recall@3 dla pieciu pytan.

Do kazdego pytania jest oznaczony jeden trafny artykul (ustalony PRZED
obejrzeniem rankingow). Trafienie w pierwszej trojce = 1 punkt, brak = 0.
recall@3 = suma punktow / 5, osobno dla kazdej metody.

Uruchom: python recall.py
"""
from search import bm25_search, elastic_ready, elastic_search, semantic_search

# (pytanie, id trafnego artykulu)
QUESTIONS = [
    ("komputer przenośny", 1),              # Nowy procesor dla laptopow
    ("telefon komórkowy", 2),               # Telefon z aparatem nocnym
    ("ochrona natury", 33),                 # Nowy park chroni rzeke
    ("energia ze słońca", 38),              # Czysta energia na osiedlu
    ("tańsze pożyczki na mieszkanie", 18),  # Bank zmienia oprocentowanie kredytow
]


def position(results, expected_id):
    """Pozycja trafnego artykulu w rankingu (1, 2, 3...) albo None."""
    ids = [result["id"] for result in results]
    return ids.index(expected_id) + 1 if expected_id in ids else None


if __name__ == "__main__":
    methods = {"BM25": bm25_search, "Semantyczne": semantic_search}

    if elastic_ready():
        methods["Elasticsearch"] = elastic_search
    else:
        print("Elasticsearch wylaczony -> brak pomiaru\n")

    hits = {name: 0 for name in methods}

    for query, expected_id in QUESTIONS:
        print(f"Pytanie: {query}  (trafny artykul: {expected_id})")

        for name, search in methods.items():
            results = search(query, 3)
            place = position(results, expected_id)

            if place is not None:
                hits[name] += 1

            top3 = [(result["id"], result["title"]) for result in results]
            print(f"  {name:13s} pozycja: {place or 'poza lista'}  top-3: {top3}")

        print()

    for name, count in hits.items():
        print(f"recall@3 {name}: {count}/{len(QUESTIONS)} = {count / len(QUESTIONS):.1f}")
