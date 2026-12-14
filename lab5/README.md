# Lab 5 — DBSCAN: kto jest szumem?

Trzy metody grupowania (K-Means, DBSCAN, Agglomerative) na tych samych 40 artykułach i 100 cechach TF-IDF z Lab 4. DBSCAN jako jedyny potrafi oznaczyć tekst jako szum (etykieta `-1`).

## Pliki

| Plik | Co robi |
|---|---|
| `compare.py` | porównanie trzech metod, przypisanie nowego tekstu do najbliższego rdzenia |
| `app.py` | API Flask na porcie 5005 |

Dane (`articles.csv`) i funkcja `fit_articles` pochodzą z katalogu `lab4`.

## Uruchomienie

```powershell
cd lab5
python compare.py
python app.py
```

Endpointy:

- `GET http://127.0.0.1:5005/api/compare` — tabela porównawcza metod
- `GET http://127.0.0.1:5005/api/noise` — artykuły oznaczone jako szum
- `POST http://127.0.0.1:5005/api/cluster/assign` z JSON `{"text": "..."}` — przypisanie nowego tekstu

## Zadanie 1 — punkt 28 w demo

| Promień (eps) | Punktów w kole (z badanym) | Rola punktu 28 |
|---:|---:|---|
| 44 | 2 | brzeg — za mało na rdzeń (próg 3), ale leży w kole innego rdzenia |
| 60 | 4 | rdzeń — 4 ≥ 3 |

W obu przypadkach cały zbiór ma 3 grupy i 4 punkty szumu z 43.

## Zadanie 2 — tabela porównawcza (EPS = 0,74, MIN_SAMPLES = 3)

| Algorytm | Grupy | Szum | Silhouette (cosine) | Ocenione teksty |
|---|---:|---:|---:|---:|
| K-Means | 5 | 0 | 0,218 | 40 |
| DBSCAN | 6 | 2 | 0,262 | 38 |
| Agglomerative | 5 | 0 | 0,218 | 40 |

Silhouette dla DBSCAN liczony jest tylko na 38 tekstach, bo 2 teksty z etykietą `-1` są pomijane. K-Means oceniony na tych samych 38 tekstach daje 0,222.

Czasów nie porównuję — pojedynczy `fit` na 40 wierszach trwa za krótko, żeby pomiar był wiarygodny.

## Zadanie 3 — trzy wartości eps (MIN_SAMPLES = 3)

| eps | Grupy | Szum | Co się dzieje |
|---:|---:|---:|---|
| 0,70 | 5 | 12 | szumem jest 8 artykułów o środowisku i 4 o kulturze |
| 0,74 | 6 | 2 | szumem zostają 2 artykuły o środowisku |
| 0,79 | 5 | 0 | artykuły Tech i Środowisko łączą się w jedną grupę (16 tekstów) |

Szum przy eps = 0,70 (12): Premiera filmu na festiwalu, Nowa powieść polskiej autorki, Spektakl po premierze, Nagroda dla tłumaczki, Nowy park chroni rzekę, Monitoring jakości powietrza, Las wraca po pożarze, Retencja wody w miastach, Odnowa mokradeł, Czysta energia na osiedlu, Odpady trafiają do recyklingu, Temperatura jezior rośnie.

Szum przy eps = 0,74 (2): Monitoring jakości powietrza, Czysta energia na osiedlu.

Artykuł, którego status się zmienił: **„Las wraca po pożarze”** — przy eps = 0,70 jest szumem, przy 0,74 należy już do grupy artykułów o środowisku.

Między 0,70 a 0,74 liczba grup rośnie z 5 do 6, mimo że zwiększamy promień: artykuły o środowisku, które wcześniej były szumem, mają już dość sąsiadów, żeby utworzyć własną grupę.

## Zadanie 4 — API

| Próba | Kod HTTP | Wynik |
|---|---:|---|
| `GET /api/compare` | 200 | tabela jak wyżej |
| `GET /api/noise` | 200 | id 34 „Monitoring jakości powietrza”, id 38 „Czysta energia na osiedlu” |
| `POST /api/cluster/assign` — „Nowa technologia urządzenia i aplikacja dla użytkowników” | 200 | `cluster_id: 0`, `distance_to_core: 0.396` |
| `POST /api/cluster/assign` — pusty tekst | 400 | `podaj niepusty tekst w polu text` |
| `POST /api/cluster/assign` — „kalafior” | 200 | `cluster_id: -1`, `reason: out_of_vocabulary`, `distance_to_core: null` |
| `POST /api/cluster/assign` — 4001 znaków | 413 | tekst za długi |

## Zadanie 5 — decyzja dla redakcji

**Wybieram K-Means do podziału na działy, a DBSCAN tylko jako sygnał „do przejrzenia”.**

- K-Means daje 5 grup po 8 artykułów — tyle, ile jest działów — i każdy tekst ma swoją grupę.
- DBSCAN jest wrażliwy na eps: zmiana z 0,70 na 0,79 zmienia szum z 12 na 0 tekstów i łączy Tech ze Środowiskiem. Przy 0,74 dzieli też Kulturę na dwie grupy po 4 teksty.
- Przykład: **„Monitoring jakości powietrza”** DBSCAN oznacza jako szum, a K-Means umieszcza razem z pozostałymi artykułami o środowisku. To zwykły artykuł działu Środowisko, więc redaktor powinien znaleźć go w tym dziale, a nie na osobnej liście.
- Wyższy silhouette DBSCAN (0,262 vs 0,218) wynika głównie z tego, że DBSCAN nie ocenia 2 najtrudniejszych tekstów (38 zamiast 40). Na tych samych 38 tekstach K-Means ma 0,222.
