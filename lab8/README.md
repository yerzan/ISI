# Lab 8 — sortownia wiadomości (klasyfikacja tekstu)

Dwa zadania klasyfikacji na TF-IDF: spam/ham (`emails.csv`, 40 wiadomości) i sentyment opinii (`reviews.csv`, 54 opinie). Trzy klasyfikatory: Naive Bayes, regresja logistyczna i Linear SVM.

## Pliki

| Plik | Co robi |
|---|---|
| `emails.csv` | 40 wiadomości: 20 spam, 20 ham |
| `reviews.csv` | 54 opinie: po 18 positive / neutral / negative |
| `classifier.py` | podział train/test, trzy modele, metryki, `classify()` |
| `app.py` | API Flask na porcie 5008 |

## Uruchomienie

```powershell
cd lab8
python classifier.py
python app.py
```

Endpointy:

- `GET http://127.0.0.1:5008/api/metrics` — metryki, macierze pomyłek i lista pomyłek
- `POST http://127.0.0.1:5008/api/classify/spam` z JSON `{"text": "..."}`
- `POST http://127.0.0.1:5008/api/classify/sentiment` z JSON `{"text": "..."}`

Przykład w PowerShell:

```powershell
$payload = @{ text = 'Kliknij link i podaj hasło' } | ConvertTo-Json -Compress
Invoke-RestMethod http://127.0.0.1:5008/api/classify/spam -Method Post -ContentType 'application/json; charset=utf-8' -Body ([Text.Encoding]::UTF8.GetBytes($payload))
```

## Zadanie 1 — przygotowanie danych

- 25% przykładów odłożone na test (`test_size=0.25`), `stratify=labels` zachowuje proporcje klas, `random_state=42` pozwala powtórzyć podział.
- Słownik TF-IDF jest uczony wyłącznie na części treningowej — `Pipeline` wywołuje `fit` tylko na `x_train`.

## Zadanie 2 — trzy modele

| Zbiór | Model | Accuracy | Macro F1 | Przykładów testowych |
|---|---|---:|---:|---:|
| Opinie | Naive Bayes | 0,929 | 0,922 | 14 |
| Opinie | Logistic Regression | 0,929 | 0,922 | 14 |
| Opinie | Linear SVM | 0,929 | 0,922 | 14 |
| Spam | Naive Bayes | 0,800 | 0,800 | 10 |
| Spam | Logistic Regression | 0,800 | 0,800 | 10 |
| Spam | Linear SVM | 0,800 | 0,800 | 10 |

Wszystkie trzy modele dają te same liczby. Przy 14 i 10 tekstach testowych jedna pomyłka to cała różnica (7,1 i 10 punktów procentowych), więc ten test nie rozstrzyga, który model jest lepszy.

## Zadanie 3 — macierze pomyłek i jedna pomyłka

Wiersze = prawdziwa klasa, kolumny = klasa przewidziana.

Opinie (Logistic Regression):

| | negative | neutral | positive |
|---|---:|---:|---:|
| **negative** | 3 | 0 | 1 |
| **neutral** | 0 | 5 | 0 |
| **positive** | 0 | 0 | 5 |

Spam (Logistic Regression):

| | ham | spam |
|---|---:|---:|
| **ham** | 4 | 1 |
| **spam** | 1 | 4 |

Wybrana pomyłka (komórka negative → positive):

- tekst: „Aktualizacja zepsuła działającą wcześniej funkcję. Oceniam zakup negatywnie.”
- prawdziwa klasa: `negative`
- przewidywanie modelu: `positive`

Możliwe wyjaśnienie: końcówka „Oceniam zakup negatywnie” różni się od pozytywnej „Oceniam zakup pozytywnie” tylko jednym słowem.

Pomyłki w spamie: „Nowa wersja umowy czeka na komentarze” (ham → spam, fałszywy alarm) i „Odbierz darmowy bon po wpłacie opłaty aktywacyjnej” (spam → ham).

## Zadanie 4 — wpływ końcówek (najważniejszy eksperyment)

| Wersja opinii | Accuracy (Logistic Regression) | Trafienia z 14 | Macro F1 |
|---|---:|---:|---:|
| pełne teksty z `reviews.csv` | 0,929 | 13 | 0,922 |
| ucięte po pierwszej kropce (`strip_cues=True`) | 0,286 | 4 | 0,299 |

Każda opinia składa się ze zdania o produkcie i powtarzalnej końcówki. Końcówek jest 8 na klasę i nigdy nie mieszają się między klasami, np.:

- positive: „Polecam ten zakup”, „To była dobra decyzja”
- negative: „Nie polecam tego zakupu”, „To był zły wybór”
- neutral: „To opis cechy”, „Podaję informację bez oceny”

Fraza, która ułatwiała rozpoznanie klasy: **„Polecam ten zakup”** (występuje tylko przy `positive`).

Po usunięciu końcówek model trafia 4 z 14 opinii — mniej niż zgadywanie jednej z najliczniejszych klas (5 z 14 = 0,357).

## Zadanie 5 — API

| Próba | Kod HTTP | Wynik |
|---|---:|---|
| `GET /api/metrics` | 200 | raport dla `sentiment` i `spam` |
| `POST /api/classify/spam` — „Kliknij link i podaj hasło” | 200 | `label: spam`, `probability_estimate: 0.553` |
| `POST /api/classify/sentiment` — „Produkt działa szybko i stabilnie” | 200 | `label: positive`, `probability_estimate: 0.456` |
| `POST /api/classify/spam` — pusty tekst | 400 | `podaj niepusty tekst w polu text` |
| `POST /api/classify/pogoda` — nieznane zadanie | 404 | `nieznane zadanie` + lista zadań |
| `POST /api/classify/spam` — 4001 znaków | 413 | tekst za długi |

`probability_estimate` pochodzi z małego modelu logistycznego i nie jest skalibrowane — nie jest miarą pewności.

## Wniosek o danych

- Wynik 0,929 jest sztuczką danych: model uczy się powtarzalnych końcówek, które po losowym podziale są i w treningu, i w teście. Uczciwszą podstawą decyzji o wdrożeniu jest wynik bez końcówek (0,286).
- Naprawa nie polega na innym modelu, tylko na innych danych: nowe opinie z innego źródła, bez powtarzalnych zakończeń, i podział, który nie rozdziela prawie identycznych tekstów między train a test.
- Zbiór jest mały i syntetyczny (40 wiadomości, 54 opinie) — służy do nauki procesu, nie do wdrożenia.
