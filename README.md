
# System rekomendacji filmów — ISI

## Opis projektu

Projekt realizowany w ramach laboratoriów z przedmiotu Inteligentne Systemy Internetowe (ISI).

Aplikacja umożliwia rekomendowanie filmów na podstawie danych o filmach oraz ocen użytkowników. Projekt rozwijany jest etapami, z zachowaniem funkcjonalności z poprzednich laboratoriów.

W projekcie wykorzystano:
- Python
- Flask
- Pandas
- Scikit-learn
- pytest
- PyTorch i sentence-transformers (tylko Lab 7 i 9)

## Funkcjonalności

### Lab 1 — API filmów

Podstawowa aplikacja Flask udostępniająca API związane z filmami.

### Lab 2 — Rekomendacje content-based

Rekomendacje filmów na podstawie ich cech tekstowych.

Wykorzystano:
- TF-IDF do reprezentacji opisów filmów,
- podobieństwo cosinusowe do porównywania filmów,
- rekomendowanie filmów podobnych do wskazanego tytułu.

Dane filmowe znajdują się w pliku `movies.csv`.

### Lab 3 — Rekomendacje kolaboratywne

Rekomendacje filmów na podstawie ocen użytkowników.

Wykorzystano:
- macierz użytkownik–film,
- centrowanie ocen względem średniej użytkownika,
- podobieństwo cosinusowe użytkowników,
- przewidywanie ocen na podstawie ocen podobnych użytkowników.

Dane o ocenach znajdują się w pliku `ratings.csv`.

Rekomendacje pomijają filmy, które użytkownik już ocenił.

### Lab 4 — Klastrowanie K-Means

Grupowanie 40 polskich artykułów bez etykiet: TF-IDF + K-Means, słowa centroidów, wykres łokcia i porównanie ustawień (ARI).

Kod, dane i wyniki: [`lab4/`](lab4/README.md).

### Lab 5 — DBSCAN i porównanie metod grupowania

K-Means, DBSCAN i Agglomerative na tych samych wektorach. DBSCAN oznacza teksty odstające jako szum (`-1`).

Kod i wyniki: [`lab5/`](lab5/README.md).

### Lab 6 — Wyszukiwarka BM25

Własny indeks odwrócony i ranking BM25 na archiwum artykułów, z filtrem działu i podświetlaniem trafień.

Kod i wyniki: [`lab6/`](lab6/README.md).

### Lab 7 — Wyszukiwanie semantyczne

To samo zapytanie w trzech silnikach: BM25, Elasticsearch (opcjonalnie) i embeddingi MiniLM. Raport porównawczy z recall@3.

Kod i raport CP-2: [`lab7/`](lab7/README.md).

### Lab 8 — Klasyfikacja tekstu

Spam/ham i sentyment opinii: Naive Bayes, regresja logistyczna i Linear SVM, macierze pomyłek i eksperyment z powtarzalnymi końcówkami.

Kod i wyniki: [`lab8/`](lab8/README.md).

### Lab 9 — Porównanie modeli

Ta sama próbka opinii w trzech modelach: Naive Bayes, mała sieć PyTorch (EmbeddingBag) i zamrożony MiniLM z regresją logistyczną.

Kod i wyniki: [`lab9/`](lab9/README.md).

### Lab 10 — Integracja

Cztery moduły (Lab 2, 3, 6 i 8) za jednym interfejsem i jednym API.

Kod, opis API i plan: [`lab10/`](lab10/README.md), [`lab10/PLAN.md`](lab10/PLAN.md).

## Struktura projektu

```text
ISI/
├── app.py              # Lab 1-3: API (port 5000)
├── recommender.py      # Lab 2-3: rekomendacje
├── movies.csv
├── ratings.csv
├── test_lab03.py
├── README.md
├── requirements.txt
├── lab4/               # K-Means (port 5004)
├── lab5/               # DBSCAN, porównanie metod (port 5005)
├── lab6/               # indeks odwrócony + BM25 (port 5006)
├── lab7/               # BM25 / Elasticsearch / MiniLM (port 5007)
├── lab8/               # klasyfikacja tekstu (port 5008)
├── lab9/               # Bayes / PyTorch / MiniLM (port 5009)
└── lab10/              # integracja (port 5010)
```


## Instalacja

Projekt wykorzystuje Python oraz biblioteki zapisane w pliku `requirements.txt`.

Zalecane jest uruchomienie aplikacji w wirtualnym środowisku.

Utworzenie środowiska:

```powershell
python -m venv .venv
```

Aktywacja środowiska w PowerShell:

```powershell
.\.venv\Scripts\Activate.ps1
```

Instalacja zależności projektu:

```powershell
python -m pip install -r requirements.txt
```

## Uruchomienie aplikacji

Po zainstalowaniu zależności uruchom aplikację:

```powershell
python app.py
```

Aplikacja będzie dostępna pod adresem:

```text
http://127.0.0.1:5000
```

## Uruchomienie laboratoriów 4–10

Każde laboratorium od 4 do 10 ma własny katalog, własny plik `app.py` i własny port. Przykład dla Lab 4:

```powershell
cd lab4
python app.py
```

| Lab | Katalog | Port | Przykładowy adres |
|---|---|---:|---|
| 4 | `lab4` | 5004 | `http://127.0.0.1:5004/api/clusters` |
| 5 | `lab5` | 5005 | `http://127.0.0.1:5005/api/compare` |
| 6 | `lab6` | 5006 | `http://127.0.0.1:5006/` |
| 7 | `lab7` | 5007 | `http://127.0.0.1:5007/api/compare?q=komputer%20przenośny` |
| 8 | `lab8` | 5008 | `http://127.0.0.1:5008/api/metrics` |
| 9 | `lab9` | 5009 | `http://127.0.0.1:5009/api/metrics` |
| 10 | `lab10` | 5010 | `http://127.0.0.1:5010/` |

Lab 7 i 9 wymagają dodatkowych bibliotek i przy pierwszym uruchomieniu pobierają model MiniLM (ok. 470 MB):

```powershell
python -m pip install -r lab7/requirements.txt
python -m pip install -r lab9/requirements.txt
```

## Testowanie

Uruchom testy Lab 3:

```powershell
python -m pytest test_lab03.py -q
```

Oczekiwany wynik po pomyślnym wykonaniu testów:

```text
13 passed
```

## API — rekomendacje kolaboratywne

Endpoint:

```text
GET /api/recommend/collaborative
```

Wymagany parametr:

| Parametr | Opis |
|---|---|
| `user` | Nazwa użytkownika, dla którego generowane są rekomendacje |

Opcjonalne parametry:

| Parametr | Domyślna wartość | Opis |
|---|---:|---|
| `top_n` | 5 | Liczba rekomendowanych filmów |
| `k` | 3 | Liczba podobnych użytkowników uwzględnianych w rekomendacji |

Przykładowe zapytanie:

```text
http://127.0.0.1:5000/api/recommend/collaborative?user=Ania&top_n=5&k=3
```

Odpowiedź zawiera:
- `user` — użytkownika, dla którego przygotowano rekomendacje,
- `recommendations` — listę rekomendowanych filmów,
- `title` — tytuł filmu,
- `predicted` — przewidywaną ocenę,
- `because` — uzasadnienie rekomendacji na podstawie ocen podobnych użytkowników.
