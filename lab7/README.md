# Lab 7 — słowo czy sens? Raport porównawczy (CP-2)

Jedno zapytanie, trzy silniki na tych samych 40 artykułach z Lab 4:

1. **BM25** — własny indeks odwrócony z Lab 6 (dopasowanie słów),
2. **Elasticsearch** — `multi_match` na polach `title^2` i `text` (opcjonalny, przez Docker),
3. **Semantyczne** — wielojęzyczny MiniLM zamienia zapytanie i artykuły na wektory (384 liczby), ranking według podobieństwa kosinusowego.

## Pliki

| Plik | Co robi |
|---|---|
| `search.py` | trzy silniki i funkcja `compare()` |
| `app.py` | API Flask na porcie 5007 |
| `recall.py` | recall@3 dla pięciu pytań |
| `check_index.py` | kontrola tworzenia indeksu Elasticsearch bez serwera (plik z kursu) |
| `compose.yaml` | lokalny Elasticsearch w Dockerze (tylko do ćwiczenia, bez uwierzytelniania) |
| `requirements.txt` | dodatkowa biblioteka: `sentence-transformers` |

## Uruchomienie

```powershell
python -m pip install -r lab7/requirements.txt
cd lab7
python search.py
python recall.py
python app.py
```

Pierwsze uruchomienie pobiera model MiniLM (ok. 470 MB).

- `GET http://127.0.0.1:5007/api/status` — stan usług
- `GET http://127.0.0.1:5007/api/compare?q=komputer%20przenośny&top_k=3` — trzy rankingi
- `GET http://127.0.0.1:5007/api/compare?q=procezor&fuzzy=1` — Elasticsearch z tolerancją literówek

Elasticsearch (opcjonalnie): `docker compose up -d` w katalogu `lab7`.

## Stan usług

`/api/status` zwraca `{"elastic": false}` — na tym komputerze nie ma Dockera, więc **kolumna Elasticsearch to „brak pomiaru”**. Porównanie obejmuje BM25 i wyszukiwanie semantyczne.

## Tabela metod

| Metoda | Co porównuje | Mocna strona | Słaba strona |
|---|---|---|---|
| BM25 (własny) | dokładne słowa (tokeny) | pełna kontrola, wynik da się policzyć ręcznie, pusta lista gdy nic nie pasuje | nie zna synonimów, odmian ani literówek |
| Elasticsearch | słowa w osobnych polach, tytuł liczony podwójnie | gotowa usługa, `fuzziness: AUTO` toleruje literówki | wymaga osobnego serwera — brak pomiaru |
| Semantyczne (MiniLM) | znaczenie całego tekstu (wektory) | znajduje parafrazy bez wspólnych słów | zawsze coś zwraca, nawet gdy nic nie pasuje; model 470 MB, wolniejszy |

## Zadanie 2 — słowa a parafraza

Trafny artykuł wybrany przed wyszukiwaniem: **001 „Nowy procesor dla laptopów”**.

| Zapytanie | BM25 | Elasticsearch | Semantyczne |
|---|---|---|---|
| `procesor laptopów` (słowa z tytułu) | pozycja 1 (wynik 8,82) | brak pomiaru | pozycja 1 (0,766) |
| `komputer przenośny` (własne słowa) | poza listą — 0 wyników | brak pomiaru | pozycja 1 (0,491) |

Pełne rankingi dla `komputer przenośny`:

| Miejsce | BM25 | Semantyczne |
|---:|---|---|
| 1 | — | [1] Nowy procesor dla laptopów (0,491) |
| 2 | — | [6] Robot w magazynie (0,446) |
| 3 | — | [4] Aktualizacja systemu mobilnego (0,428) |

BM25 zwraca pustą listę, bo w korpusie nie ma słów „komputer” ani „przenośny” — jest tylko forma „laptopów”. To nie jest zepsuty indeks: bez wspólnego słowa nie ma czego punktować. MiniLM znajduje artykuł, bo „laptop” i „komputer przenośny” mają bliskie wektory.

**Wynik, który wygląda dobrze, ale jest nietrafny:** drugie miejsce w rankingu semantycznym, „Robot w magazynie” (0,446), nie ma nic wspólnego z komputerem przenośnym, a jego wynik jest niewiele niższy od trafnego artykułu.

## Zadanie 3 — literówka `procezor`

| Silnik | Wynik |
|---|---|
| BM25 | 0 wyników (słowa „procezor” nie ma w indeksie) |
| Elasticsearch bez `fuzzy` | brak pomiaru |
| Elasticsearch z `fuzziness: AUTO` | brak pomiaru |
| Semantyczne | [6] Robot w magazynie (0,287), [14] Kolarski etap w górach (0,244), [11] Turniej tenisowy w hali (0,177) |

Wyszukiwanie semantyczne nie poradziło sobie z literówką: artykułu o procesorze nie ma w pierwszej trójce, a wszystkie trzy wyniki są niezwiązane z pytaniem (fałszywe trafienia).

## Zadanie 4 — recall@3

Pięć pytań, do każdego oznaczony jeden trafny artykuł (ustalony przed obejrzeniem rankingów). Trafienie w pierwszej trójce = 1, brak = 0.

| Pytanie | Trafny artykuł | BM25 | Semantyczne |
|---|---|---|---|
| komputer przenośny | [1] Nowy procesor dla laptopów | poza listą | pozycja 1 |
| telefon komórkowy | [2] Telefon z aparatem nocnym | pozycja 1 | pozycja 1 |
| ochrona natury | [33] Nowy park chroni rzekę | pozycja 1 | pozycja 2 |
| energia ze słońca | [38] Czysta energia na osiedlu | pozycja 1 | pozycja 1 |
| tańsze pożyczki na mieszkanie | [18] Bank zmienia oprocentowanie kredytów | poza listą | pozycja 2 |

| Metoda | Obliczenie | recall@3 |
|---|---|---:|
| BM25 | (0 + 1 + 1 + 1 + 0) / 5 | 0,6 |
| Elasticsearch | brak pomiaru | — |
| Semantyczne | (1 + 1 + 1 + 1 + 1) / 5 | 1,0 |

BM25 przegrywa na dwóch pytaniach, które nie mają ani jednego wspólnego słowa z artykułem. Tam, gdzie pytanie zawiera słowo z artykułu („telefon”, „ochrona”, „energia”), BM25 trafia na pierwszym miejscu.

Pięć pytań to bardzo mała próba — jedno pytanie zmienia recall@3 o 0,2.

## Schemat systemu

```text
KLIENT (przeglądarka / curl)
   │  GET /api/compare?q=...&top_k=3&fuzzy=0
   ▼
API · Flask (lab7/app.py)
   │  walidacja: q 1-200 znaków, top_k 1-10, fuzzy 0/1  →  błąd 400
   ▼
compare() (lab7/search.py)
   ├─► BM25 ─────────► indeks odwrócony (lab6/search_engine.py)
   ├─► Elasticsearch ► multi_match title^2 + text (Docker, opcjonalny)
   └─► Semantyczne ──► MiniLM: wektor zapytania · wektory 40 artykułów
   │
   ▼                       wspólne dane: lab4/articles.csv
JSON: {"query", "bm25", "elastic", "semantic"}
```

## Zadanie 5 — decyzja: kiedy która metoda

- **BM25**, gdy użytkownik wpisuje dokładne słowa z tekstu, nazwy własne albo identyfikatory. Przykład: `procesor laptopów` → artykuł 001 na pierwszym miejscu. BM25 uczciwie zwraca pustą listę, gdy nic nie pasuje.
- **Wyszukiwanie semantyczne**, gdy użytkownik pyta własnymi słowami. Przykład: `komputer przenośny` i `tańsze pożyczki na mieszkanie` — BM25 zwraca 0 wyników, MiniLM znajduje trafny artykuł w pierwszej trójce.
- **Obie metody razem**: najpierw BM25, a gdy lista jest pusta — wyniki semantyczne z wyraźnym oznaczeniem, że to „podobne tematy”. Samo wyszukiwanie semantyczne zawsze coś zwraca, także dla literówki `procezor`, gdzie wszystkie trzy wyniki są nietrafne.

Do uzupełnienia po uruchomieniu Dockera: kolumna Elasticsearch i próba z `fuzziness: AUTO` dla literówki.
