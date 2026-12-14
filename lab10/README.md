# Lab 10 — zintegrowany system

Jeden serwis Flask, który spina moduły z wcześniejszych laboratoriów za jednym interfejsem i jednym API. Plik `app.py` nie liczy modeli — importuje gotowe funkcje, sprawdza parametry i zamienia wynik na JSON.

## Moduły

| Moduł | Skąd | Endpoint |
|---|---|---|
| Rekomendacje content-based (opis filmu) | Lab 2 (TF-IDF + cosine) | `GET /api/recommend/content?title=Inception&top_n=3` |
| Rekomendacje collaborative (oceny użytkowników) | Lab 3 (sąsiedzi, średnia ważona) | `GET /api/recommend/collaborative?user=Ania&top_n=3` |
| Wyszukiwanie artykułów | Lab 6 (indeks odwrócony + BM25) | `GET /api/search?q=wynik&top_n=3&category=Sport` |
| Klasyfikacja opinii | Lab 8 (TF-IDF + regresja logistyczna) | `POST /api/feedback` (JSON `{"text": "..."}`) |
| Katalog danych | Lab 2 / 3 / 6 | `GET /api/catalog` |
| Stan systemu | bezpośrednio w aplikacji | `GET /api/health` |

## Pliki

| Plik | Co robi |
|---|---|
| `app.py` | API: walidacja wejścia i wywołanie modułów |
| `index.html` | interfejs: cztery formularze korzystające z API |
| `PLAN.md` | plan projektu, wybory modeli, próba odbiorowa własnej zmiany |
| `requirements.txt` | zależności |

## Uruchomienie

```powershell
cd lab10
python -m pip install -r requirements.txt
python app.py
```

Interfejs: `http://127.0.0.1:5010/`

```powershell
curl.exe http://127.0.0.1:5010/api/health
curl.exe http://127.0.0.1:5010/api/catalog
```

`/api/health` zwraca: 24 filmy, 12 użytkowników, 40 artykułów.

## Endpoint → moduł

| Endpoint | Parametr wejściowy | Plik danych | Funkcja | Typ wyniku |
|---|---|---|---|---|
| `GET /api/recommend/content` | `title`, `top_n` | `movies.csv` (opisy filmów) | `recommender.recommend` | lista filmów z `score` (podobieństwo) |
| `GET /api/recommend/collaborative` | `user`, `top_n` | `ratings.csv` (oceny użytkowników) | `recommender.recommend_collaborative` | lista filmów z `predicted` i `because` |
| `GET /api/search` | `q`, `top_n`, `category` | `lab4/articles.csv` | `lab6.search_engine.search` | lista artykułów z `score` (BM25) |
| `POST /api/feedback` | JSON `text` | `lab8/reviews.csv` | `lab8.classifier.classify` | `label` + `probability_estimate` |

Rekomendacje content-based korzystają z danych o **filmach** (opisy), a collaborative z **ocen użytkowników** — tytuły służą tam tylko do wyświetlenia wyniku.

## Schemat przepływu

```text
PRZEGLĄDARKA (index.html: formularz + fetch)  /  curl
   │  żądanie HTTP
   ▼
FLASK (lab10/app.py)
   │  walidacja wejścia → 400 / 404 / 413
   ├─► /api/recommend/content ───────► TF-IDF + cosine ───────────► movies.csv         (Lab 2)
   ├─► /api/recommend/collaborative ─► sąsiedzi + średnia ważona ─► ratings.csv        (Lab 3)
   ├─► /api/search ──────────────────► indeks odwrócony + BM25 ───► lab4/articles.csv  (Lab 6)
   └─► /api/feedback ────────────────► TF-IDF + regresja log. ────► lab8/reviews.csv   (Lab 8)
   │
   ▼
JSON (query + results · label + probability_estimate · error)
```

## Przykładowe wyniki czterech formularzy

| Formularz | Wejście | Jeden wynik |
|---|---|---|
| Film podobny do filmu | `Inception` | Blade Runner 2049 (sci-fi\|mystery), podobieństwo 0,091 |
| Film dla użytkownika | `Ania` | Fight Club, przewidywana ocena 4,31, bo ocenili: Celina, Jacek, Kasia |
| Artykuł z archiwum | `wynik`, dział Sport | Transfer przed sezonem [Sport], BM25 1,8784 |
| Opinia klienta | „Produkt działa szybko i stabilnie.” | `positive`, oszacowanie 0,456 |

## Kody błędów

| Próba | Kod | Komunikat |
|---|---:|---|
| `GET /api/recommend/content?title=` (pusty tytuł) | 400 | `podaj title i top_n od 1 do 10` |
| `GET /api/recommend/content?title=Nieznany` | 404 | `nie znam takiego filmu` |
| `GET /api/recommend/content?title=Inception&top_n=0` | 400 | `podaj title i top_n od 1 do 10` |
| `GET /api/recommend/collaborative?user=Zzz` | 404 | `nie znam takiego uzytkownika` |
| `GET /api/search?q=` + 201 znaków | 400 | `podaj q (1-200 znakow) i top_n od 1 do 10` |
| `GET /api/search?q=wynik&category=Polityka` | 400 | `nieznany dzial` + lista działów |
| `POST /api/feedback` — uszkodzony JSON `{` | 400 | `podaj niepusty tekst w polu text` |
| `POST /api/feedback` — 4001 znaków | 413 | `tekst jest za dlugi (maks. 4000 znakow)` |

Pusty parametr to błąd klienta (400), a nieznany film lub użytkownik to brak zasobu (404). W przeglądarce błąd jest pokazywany jako czytelny komunikat, np. „Błąd 400: podaj niepusty tekst w polu text”.

Uszkodzony JSON i za długą opinię można sprawdzić bez serwera:

```powershell
python -c "from app import app; c=app.test_client(); print(c.post('/api/feedback', data='{', content_type='application/json').status_code)"
python -c "from app import app; c=app.test_client(); print(c.post('/api/feedback', json={'text': 'x'*4001}).status_code)"
```

## Własna zmiana: filtr działu artykułu

Ścieżka „Wyszukiwanie”: filtr działu dodany od API po interfejs.

- **API**: `GET /api/search` przyjmuje parametr `category` i przekazuje go do `search()` z `lab6/search_engine.py`. Nieznany dział daje 400 z listą działów.
- **Interfejs**: w formularzu „Artykuł z archiwum” jest lista wyboru działu, wypełniana z `/api/catalog`.

| Żądanie | Kod | Wynik |
|---|---:|---|
| `GET /api/search?q=wynik&category=Sport` (poprawne) | 200 | 5 artykułów, wszystkie z działu Sport |
| `GET /api/search?q=wynik&category=Kultura` (pusta lista) | 200 | `results: []`, w interfejsie „Brak wyników.” |
| `GET /api/search?q=wynik&category=Polityka` (błędne) | 400 | `nieznany dzial` |

Ograniczenie, którego ta zmiana nie usuwa: BM25 nadal dopasowuje tylko dokładne słowa — nie znajdzie artykułu po synonimie ani przy literówce (Lab 7).

## Trzy ograniczenia systemu

1. **Dane są małe i syntetyczne** (24 filmy, 12 użytkowników, 40 artykułów, 54 opinie) — wyniki nie dowodzą działania na prawdziwych danych. Klasyfikator opinii po usunięciu powtarzalnych końcówek ma accuracy tylko 0,286 (Lab 8).
2. **Zimny start** — rekomendacje collaborative nie działają dla nowego użytkownika bez ocen ani dla filmu, którego nikt nie ocenił. Nowy artykuł wymaga przebudowy indeksu (restartu serwera).
3. **Brak warstwy produkcyjnej** — serwer deweloperski Flask, brak bazy danych, logowania, monitoringu i cache; modele są liczone przy starcie i trzymane w pamięci, a opinie nie są nigdzie zapisywane.

## Do uzupełnienia przed obroną CP-3

- zrzut ekranu działającego interfejsu (`http://127.0.0.1:5010/`),
- uwagi drugiej pary po przeglądzie kodu i jedna poprawka po uwagach (`PLAN.md`),
- informacja, gdzie AI pomogło i co zostało sprawdzone ręcznie.
