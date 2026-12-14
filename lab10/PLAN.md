# PLAN.md: projekt inteligentnego systemu internetowego

Dokument oddawany razem z kodem na checkpoint **CP-3** (Lab 10).

## 1. Cel i zakres

System odpowiada na cztery pytania klienta w jednym API:

1. „Co jeszcze obejrzę?” — rekomendacje content-based, czyli na podstawie opisu (Lab 2),
2. „Co polubili podobni do mnie?” — rekomendacje collaborative, czyli na podstawie ocen (Lab 3),
3. „Gdzie pisaliśmy o X?” — wyszukiwanie z rankingiem BM25 (Lab 6),
4. „Jaki sentyment ma ta opinia?” — klasyfikacja tekstu (Lab 8).

## 2. Schemat blokowy

```text
KLIENT (przeglądarka / curl)
   │  żądanie HTTP
   ▼
API · Flask  (lab10/app.py)
   │  walidacja wejścia (400/404/413)
   ├─► /api/recommend/content ─► TF-IDF + cosine ─► movies.csv                    (Lab 2)
   ├─► /api/recommend/collaborative ─► sąsiedzi + średnia ważona ─► ratings.csv   (Lab 3)
   ├─► /api/search ─► indeks odwrócony + BM25 ─► lab4/articles.csv                (Lab 6)
   └─► /api/feedback ─► TF-IDF + klasyfikator ─► etykieta                         (Lab 8)
   │
   ▼
JSON (query/results · label/probability_estimate · error)
```

## 3. Harmonogram

| Kiedy | Kamień milowy | Efekt w repo |
|---|---|---|
| Lab 1 | API i repozytorium | `app.py`, `.gitignore`, pierwszy commit |
| Lab 2-3 (**CP-1**) | rekomendacje | `recommender.py`, endpointy rekomendacji |
| Lab 4-5 | klastrowanie treści | `lab4/cluster.py`, `lab5/compare.py`, wykres łokcia, silhouette |
| Lab 6-7 (**CP-2**) | wyszukiwanie i ranking | `lab6/search_engine.py`, `lab7/search.py`, raport porównawczy |
| Lab 8-9 | klasyfikacja | `lab8/classifier.py`, `lab9/compare.py`, macierze pomyłek, porównanie modeli |
| Lab 10 (**CP-3**) | integracja | `lab10/app.py`, `lab10/index.html` + ten dokument |

## 4. Podział ról w parze

- Osoba A: [imię] — warstwa API, walidacje, integracja modułów
- Osoba B: [imię] — modele ML, metryki, dokumentacja

Po każdej części zadania zamieniamy się rolami. Partner sprawdza zmianę i zapisuje wynik próby.

### Próba odbiorowa własnej zmiany

- **Co zmieniamy:** filtr działu artykułu w wyszukiwarce — parametr `category` w `GET /api/search` oraz lista wyboru działu w formularzu „Artykuł z archiwum”.
- **Jakie dane wpisuje osoba sprawdzająca:**
  1. zapytanie `wynik`, dział `Sport`,
  2. zapytanie `wynik`, dział `Kultura`,
  3. adres `http://127.0.0.1:5010/api/search?q=wynik&category=Polityka`.
- **Oczekiwana odpowiedź:**
  1. status 200 i lista artykułów wyłącznie z działu Sport,
  2. status 200 i pusta lista — w interfejsie napis „Brak wyników.”,
  3. status 400 z komunikatem `nieznany dzial` i listą poprawnych działów.
- **Wynik próby (własny):** wszystkie trzy przypadki zgodne z oczekiwaniem — (1) 5 artykułów, wszystkie Sport, pierwszy „Transfer przed sezonem” z wynikiem 1,8784; (2) pusta lista; (3) status 400.
- **Uwagi drugiej pary:** […]
- **Poprawka po uwagach:** […]

## 5. Wybory modeli i uzasadnienie

| Decyzja | Wybór | Uzasadnienie (metryka) |
|---|---|---|
| Reprezentacja tekstu | TF-IDF | Lab 4: przy 100 cechach ARI = 1,000 względem działów; więcej cech pogarsza wynik (300 cech, `min_df=1`: ARI = 0,591) |
| Rekomendacje | content-based + collaborative | content-based działa dla każdego filmu z opisem, collaborative daje przewidywaną ocenę z uzasadnieniem (Ania → Fight Club 4,31, bo ocenili Celina, Jacek, Kasia) |
| Wyszukiwanie | BM25 (własny) | Lab 7: recall@3 = 0,6 dla BM25 i 1,0 dla MiniLM na 5 pytaniach. W systemie zostaje BM25: nie wymaga modelu 470 MB, wynik da się policzyć ręcznie i zwraca pustą listę, gdy nic nie pasuje. Koszt: nie znajduje parafraz |
| Klasyfikacja | LogisticRegression | Lab 8: macro F1 = 0,922 (tak samo jak Naive Bayes i Linear SVM), ale jako jedyna zwraca `probability_estimate`. Uwaga: bez powtarzalnych końcówek macro F1 = 0,299 |

## 6. Ograniczenia i ryzyka

- dane ćwiczeniowe są małe i syntetyczne (24 filmy, 40 artykułów, 54 opinie, 40 wiadomości), więc nie dowodzą działania produkcyjnego,
- wynik klasyfikatora opinii zależy od powtarzalnych końcówek: accuracy spada z 0,929 do 0,286 po ich usunięciu (Lab 8),
- brak warstwy produkcyjnej: cache, kolejka zadań, monitoring, baza danych, procesy robocze WSGI,
- zimny start (cold start) w collaborative dla nowych użytkowników i filmów bez ocen; nowe dokumenty wymagają przebudowy indeksu,
- BM25 nie zna synonimów, odmian ani literówek (`smartfon`, `procezor` → 0 wyników),
- dryf danych: opinie zmieniają język, modele i indeks trzeba przebudowywać.

## 7. Co dalej

- [ ] własne dane testowe (nowe źródło opinii, nowe produkty),
- [ ] pomiar pełnej ścieżki żądania (reprezentacja + predykcja) na rozgrzanych modelach,
- [ ] wyszukiwanie hybrydowe: BM25, a przy pustej liście wyniki semantyczne (Lab 7),
- [ ] test A/B lub offline na odłożonym zbiorze z ustaloną metryką biznesową.
