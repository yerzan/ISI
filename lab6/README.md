# Lab 6 — indeks odwrócony i BM25

Własna wyszukiwarka na 40 artykułach z Lab 4: indeks odwrócony (słowo → dokumenty) i ranking BM25.

## Pliki

| Plik | Co robi |
|---|---|
| `search_engine.py` | tokenizacja, indeks odwrócony, BM25, `search()`, `suggest()` |
| `app.py` | API Flask na porcie 5006 |
| `index.html` | prosty klient API: filtr działu i podświetlanie trafień przez `<mark>` |

Dane: `../lab4/articles.csv`.

## Uruchomienie

```powershell
cd lab6
python search_engine.py
python app.py
```

- `http://127.0.0.1:5006/` — formularz wyszukiwania
- `GET /api/search?q=procesor&top_k=3` — ranking BM25
- `GET /api/search?q=wynik&category=Sport` — z filtrem działu
- `GET /api/index/technologia` — lista wystąpień jednego hasła

## Zadanie 1 — indeks

Archiwum: 40 dokumentów, 516 haseł, średnia długość 18,9 tokenów.

- Miniindeks w demo (artykuły 001, 002, 004, 005) dla hasła `technologia` zwraca: **001, 004, 005**.
- Pełny indeks: `index["technologia"] = {1: 1, 4: 1, 5: 1, 8: 1}`, czyli `df = 4`.
- W demo brakowało identyfikatora **008** — tego artykułu nie ma w miniindeksie. Artykuł 002 nie jest trafieniem, bo zawiera formę „technologii”, a indeks nie zna odmian.
- `index["procesor"] = {1: 2}` — `tf = 2`, `df = 1`.

## Zadanie 2 — rankingi

| Zapytanie | Miejsce 1 | Wynik BM25 | Pasujące słowa |
|---|---|---:|---|
| `procesor` | [1] Nowy procesor dla laptopów | 4,411 | „procesor” w tytule i w treści (tf = 2) |
| `procesor laptopów` | [1] Nowy procesor dla laptopów | 8,822 | „procesor” (tf = 2) i „laptopów” (tf = 2) |

Drugie zapytanie zwraca ten sam artykuł, ale z dwa razy większym wynikiem: BM25 sumuje wkłady obu słów, a oba występują tylko w artykule 1.

Zapytanie `technologia urządzenia`:

| Miejsce | Wynik | Artykuł |
|---:|---:|---|
| 1 | 3,957 | [5] Bezpieczeństwo haseł w chmurze |
| 2 | 3,875 | [1] Nowy procesor dla laptopów |
| 3 | 2,253 | [4] Aktualizacja systemu mobilnego |
| 4 | 2,071 | [8] Badanie wydajności kart graficznych |
| 5 | 1,921 | [6] Robot w magazynie |

## Zadanie 3 — wpływ długości dokumentu

Hasło `technologia` ma `df = 4` i w każdym z czterech artykułów `tf = 1`. Różni je tylko długość:

| Artykuł | Długość (tokeny) | Wynik BM25 |
|---|---:|---:|
| [4] Aktualizacja systemu mobilnego | 18 | 2,253 |
| [5] Bezpieczeństwo haseł w chmurze | 20 | 2,158 |
| [1] Nowy procesor dla laptopów | 21 | 2,113 |
| [8] Badanie wydajności kart graficznych | 22 | 2,071 |

Im dłuższy dokument, tym niższy wynik przy tym samym `tf` (kara za długość, parametr `b = 0,75`). Dla długości równej średniej (18,9) wkład słowa jest równy samemu IDF ≈ 2,209.

IDF: `procesor` (df = 1) ma 3,308, `technologia` (df = 4) ma 2,209. Większe IDF ma `procesor`, bo występuje tylko w jednym dokumencie — rzadkie słowo lepiej odróżnia dokumenty.

Remis: dla zapytania `wynik` artykuły 13 i 16 mają ten sam wynik 1,8784 — pierwszy jest ten z mniejszym id (13).

## Zadanie 4 — API i widok

| Próba | Kod HTTP | Wynik |
|---|---:|---|
| `/api/search?q=technologia` | 200 | 4 wyniki, wszystkie z działu Tech |
| `/api/search?q=technologia&category=Sport` | 200 | pusta lista (filtr działa — brak tekstów z innego działu) |
| `/api/search?q=wynik&category=sport` | 200 | 3 wyniki, tylko Sport (wielkość liter bez znaczenia) |
| `/api/search?q=procezor` | 200 | pusta lista + `suggestions: {"procezor": "procesor"}` |
| `/api/search?q=` | 400 | `q musi miec od 1 do 200 znakow` |
| `/api/search?q=procesor&top_k=0` | 400 | `top_k musi byc od 1 do 20` |
| `/api/search?q=procesor&category=Polityka` | 400 | `nieznana kategoria` + lista działów |

Nieznane słowo to nie błąd — takiego napisu po prostu nie ma w indeksie, więc lista jest pusta (200). Puste zapytanie to błąd klienta (400).

Podświetlanie w `index.html` tworzy elementy `<mark>` jako węzły DOM i wstawia tekst przez `textContent`, więc tekst z API nigdy nie jest interpretowany jako HTML.

## Gdzie indeks słów zawodzi (do Lab 7)

Zapytanie `smartfon` zwraca 0 wyników, chociaż artykuł 002 „Telefon z aparatem nocnym” opisuje telefon. Indeks porównuje dokładne napisy, nie znaczenia — nie zna synonimów ani odmian (`urządzenia` i `urządzeń` to dwa osobne hasła).
