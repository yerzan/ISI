# Lab 4 — K-Means: redakcja bez etykiet

40 polskich artykułów (`articles.csv`) → TF-IDF → K-Means. Model nie widzi kolumny `source` — służy ona tylko do kontroli wyniku po treningu.

## Pliki

| Plik | Co robi |
|---|---|
| `articles.csv` | 40 artykułów: `id`, `title`, `text`, `source` |
| `cluster.py` | TF-IDF + K-Means, słowa centroidów, dane do wykresu łokcia |
| `app.py` | API Flask na porcie 5004 |
| `eksperyment.py` | porównanie ustawień `max_features` / `min_df` + ARI |
| `wykres_elbow.py` | rysuje wykres łokcia do pliku `elbow.png` |

## Uruchomienie

```powershell
cd lab4
python cluster.py
python eksperyment.py
python app.py
```

Endpointy:

- `GET http://127.0.0.1:5004/api/clusters` — lista 5 klastrów
- `GET http://127.0.0.1:5004/api/clusters/0` — jeden klaster (200)
- `GET http://127.0.0.1:5004/api/clusters/99` — nieistniejący klaster (404 + JSON z `error`)
- `GET http://127.0.0.1:5004/api/elbow` — pary `k` → `inertia` dla k = 2..8

## Wyniki (k = 5, 100 cech)

Macierz TF-IDF: `(40, 100)`. Kolumna `source` ma 5 różnych wartości.

| Klaster | Artykułów | Słowa centroidu | Moja nazwa |
|---|---:|---|---|
| 0 | 8 | urządzenia, technologii, użytkowników, technologia, sprawdzają, urządzeń | Technologia |
| 1 | 8 | wynik, trening, zawodników, zawodnicy, zawodami, trener | Sport |
| 2 | 8 | artystów, publicznością, podczas, artyści, publiczność, to | Kultura |
| 3 | 8 | koszty, rynek, firmy, rynku, firm, porównują | Biznes |
| 4 | 8 | przyrody, klimat, środowiska, zmian, badacze, skutki | Środowisko |

## Porównanie ustawień (`eksperyment.py`)

| max_features | min_df | Rzeczywista liczba cech | ARI | Inercja |
|---:|---:|---:|---:|---:|
| 100 | 2 | 100 | 1,000 | 26,663 |
| 300 | 2 | 119 | 0,875 | 27,644 |
| 300 | 1 | 300 | 0,591 | 31,713 |

Wnioski:

- `max_features` to limit, a nie obietnica: przy `min_df=2` słów występujących w co najmniej 2 artykułach jest tylko 119, więc limit 300 nie zostaje wykorzystany.
- Więcej cech nie znaczy lepiej. Przy 300 cechach (`min_df=1`) dochodzą słowa występujące w jednym artykule i ARI spada z 1,000 do 0,591.
- Inercji z różnych wierszy tabeli nie wolno porównywać — po zmianie słownika to inna przestrzeń cech.

## Wykres łokcia (100 cech)

| k | 2 | 3 | 4 | 5 | 6 | 7 | 8 |
|---|---:|---:|---:|---:|---:|---:|---:|
| inercja | 34,352 | 31,841 | 29,585 | 27,031 | 24,884 | 23,217 | 21,117 |

Wykres: `elbow.png` (`wykres_elbow.py`).

**Wybrane k = 5.** Na wykresie nie ma ostrego łokcia — inercja spada równo, o około 2 na każdy kolejny klaster — więc sam wykres nie rozstrzyga. Za k = 5 przemawia treść: każda grupa ma czytelne słowa centroidu i po 8 artykułów, a ARI względem `source` wynosi 1,000.

Uwaga: `/api/elbow` używa `n_init=10`, a model główny `n_init=20`, dlatego inercja dla k = 5 różni się (27,031 vs 26,663).
