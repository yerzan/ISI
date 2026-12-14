# Lab 9 — co pamięta model? (porównanie trzech modeli)

Ta sama próbka opinii (54 opinie z Lab 8, **bez powtarzalnych końcówek**, 40 treningowych i 14 testowych) trafia do trzech modeli:

1. **Naive Bayes** na TF-IDF — punkt odniesienia z Lab 8,
2. **EmbeddingBag PyTorch** — mała sieć neuronowa uczona od zera (60 epok),
3. **MiniLM + LR** — zamrożony, gotowy Transformer zamienia opinię na wektor 384 liczb, a uczymy tylko regresję logistyczną.

## Pliki

| Plik | Co robi |
|---|---|
| `compare.py` | trening i ocena trzech modeli, `predict()` dla własnej opinii |
| `app.py` | API Flask na porcie 5009 |
| `requirements.txt` | dodatkowe biblioteki: `torch`, `sentence-transformers` |

Dane pochodzą z `../lab8/reviews.csv`, model MiniLM z `../lab7/search.py`.

## Uruchomienie

```powershell
python -m pip install -r lab9/requirements.txt
cd lab9
python compare.py
python app.py
```

Endpointy:

- `GET http://127.0.0.1:5009/api/metrics` — raport trzech modeli
- `POST http://127.0.0.1:5009/api/predict` z JSON `{"text": "..."}` — ta sama opinia do trzech modeli

## Zadanie 1 — wspólny test

`load("sentiment", strip_cues=True)` ucina każdą opinię na pierwszej kropce, więc powtarzalne końcówki znikają przed podziałem. Wszystkie trzy metody używają tego samego podziału (`test_size=0.25`, `random_state=42`, `stratify`) i każda ocenia **14 tekstów** (`test_size: 14` w raporcie).

## Zadanie 2 — wyniki

| Model | Accuracy | Trafienia z 14 | Macro F1 | Czas predykcji 14 tekstów |
|---|---:|---:|---:|---:|
| Naive Bayes | 0,286 | 4 | 0,299 | 0,1 ms |
| EmbeddingBag PyTorch | 0,357 | 5 | 0,366 | 2,7 ms |
| MiniLM + LR | 0,714 | 10 | 0,715 | 46,1 ms |

Kolejność modeli jest taka sama według accuracy i według macro F1.

Macierze pomyłek (wiersze = prawdziwa klasa, kolumny = przewidziana; kolejność: negative, neutral, positive):

| Model | Macierz |
|---|---|
| Naive Bayes | `[[1, 2, 1], [3, 2, 0], [4, 0, 1]]` |
| EmbeddingBag PyTorch | `[[1, 1, 2], [2, 3, 0], [4, 0, 1]]` |
| MiniLM + LR | `[[3, 1, 0], [0, 3, 2], [1, 0, 4]]` |

Co obejmuje pomiar czasu:

- Naive Bayes — tylko `predict` (bez liczenia TF-IDF),
- EmbeddingBag — tylko przejście przez sieć (bez tokenizacji),
- MiniLM + LR — kodowanie 14 tekstów przez MiniLM **i** klasyfikację.

Czasy nie mają więc tego samego zakresu, pochodzą z jednego uruchomienia i zależą od komputera. Nie obejmują pobrania ani ładowania modelu.

Przykładowa pomyłka MiniLM + LR: „Klawiatura ma układ polski” — prawdziwa klasa `neutral`, przewidziana `positive` (komórka neutral → positive).

## Zadanie 3 — rozbieżność między modelami

| Opinia | Moja etykieta | Naive Bayes | EmbeddingBag | MiniLM + LR |
|---|---|---|---|---|
| „Ekran ma wyraźne kolory” | positive | negative (0,374) | neutral (0,854) | positive (0,390) |
| „Paczka przyszła we wtorek” | neutral | negative (0,423) | negative (0,927) | neutral (0,349) |
| „Bateria szybko się wyczerpuje.” | negative | negative (0,356) | negative (1,000) | negative (0,538) |

Wyjaśnienie: w danych treningowych słowo „ekran” występuje tylko w opinii negatywnej („Ekran migocze i męczy oczy”). Modele oparte na słowach widziały to słowo wyłącznie w złym kontekście, a MiniLM patrzy na znaczenie całego zdania.

Sprawdzenie na drugim zdaniu: „paczka” też występuje w treningu tylko w opinii negatywnej („Paczka dotarła uszkodzona i mokra”). Zdanie „Paczka przyszła we wtorek” Bayes i sieć oznaczają jako `negative`, a MiniLM jako `neutral` — zgodnie z przewidywaniem.

Wartości `score` nie są skalibrowane i nie wolno ich porównywać między modelami (sieć zwraca 1,000 nawet wtedy, gdy się myli).

## Zadanie 4 — rozmiar wektora (EMBEDDING_DIM)

| EMBEDDING_DIM | Accuracy sieci | Trafienia z 14 | Macro F1 |
|---:|---:|---:|---:|
| 64 | 0,357 | 5 | 0,366 |
| 16 | 0,357 | 5 | 0,366 |

Liczba trafień jest taka sama (5 z 14), zmieniła się tylko jedna z pomyłek. Różnica jest więc mniejsza niż jedna pomyłka na teście — przy 40 tekstach treningowych rozmiar wektora nie jest tym, co ogranicza sieć. Zmiana dotyczy tylko małej sieci; MiniLM jest zamrożony i jego wyniki się nie zmieniają.

Po próbie w `compare.py` przywrócona jest wartość `EMBEDDING_DIM = 64`.

## Zadanie 5 — walidacja API

| Próba | Oczekiwany kod | Otrzymany kod |
|---|---:|---:|
| `POST /api/predict` — pusty tekst | 400 | 400 |
| `POST /api/predict` — 4001 znaków | 413 | 413 |

## Wniosek i plan większego testu

Na tej próbce najlepszy jest MiniLM + LR (10 z 14), ale jest też najwolniejszy. Na 14 tekstach jedna pomyłka to ponad 7 punktów procentowych, więc wynik mówi tylko, co udało się osiągnąć tym trzem przepisom na tych danych — nie który model jest lepszy w ogóle.

Plan większego testu:

- **Osobne źródło opinii** — prawdziwe opinie klientów (np. ze sklepu lub formularza), a nie syntetyczne zdania z jednego szablonu.
- **Nowe produkty** — w teście produkty, których nie ma w treningu, żeby model nie rozpoznawał klasy po nazwie produktu.
- **Liczebność** — co najmniej 200 opinii na klasę w teście, wtedy jedna pomyłka to mniej niż 0,2 punktu procentowego.
- **Metryka** — macro F1 oraz recall klasy `negative`, bo dla zespołu obsługi najdroższa jest przeoczona negatywna opinia.
- **Czas** — pomiar pełnej ścieżki (reprezentacja + predykcja) na rozgrzanych modelach, kilka powtórzeń.
