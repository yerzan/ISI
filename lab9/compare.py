"""LAB 9 - ta sama probka opinii, trzy podejscia:

1. Naive Bayes na TF-IDF            (baza z Lab 8)
2. mala siec EmbeddingBag w PyTorch (uczona od zera)
3. zamrozony MiniLM + Logistic Regression (uczymy tylko glowice)

Uruchom: python compare.py
"""
from functools import lru_cache
from pathlib import Path
import re
import sys
from time import perf_counter

import numpy as np
import torch
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import accuracy_score, confusion_matrix, f1_score
from sklearn.model_selection import train_test_split
from sklearn.naive_bayes import MultinomialNB

# Dane z Lab 8, model MiniLM z Lab 7
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from lab8.classifier import load  # noqa: E402
from lab7.search import semantic_index  # noqa: E402

LABELS = ["negative", "neutral", "positive"]
EMBEDDING_DIM = 64      # rozmiar wektora slowa w malej sieci (zadanie: zmien na 16)
TOKEN_RE = re.compile(r"\w+", re.UNICODE)

torch.set_num_threads(2)


def batches(texts, vocabulary):
    """Zamienia teksty na numery tokenow dla EmbeddingBag.

    Nieznane slowo dostaje id 0 (padding_idx=0 pomija je przy sredniej).
    """
    ids, offsets = [], []

    for text in texts:
        offsets.append(len(ids))
        ids.extend(vocabulary.get(token, 0)
                   for token in TOKEN_RE.findall(text.lower()))

        if len(ids) == offsets[-1]:     # tekst bez tokenow
            ids.append(0)

    return (torch.tensor(ids, dtype=torch.long),
            torch.tensor(offsets, dtype=torch.long))


class ReviewNet(torch.nn.Module):
    """Srednia wektorow slow (EmbeddingBag) + dwie warstwy liniowe."""

    def __init__(self, vocabulary_size):
        super().__init__()
        self.embedding = torch.nn.EmbeddingBag(
            vocabulary_size, EMBEDDING_DIM, mode="mean", padding_idx=0
        )
        self.head = torch.nn.Sequential(
            torch.nn.Linear(EMBEDDING_DIM, 64),
            torch.nn.ReLU(),
            torch.nn.Linear(64, len(LABELS)),
        )

    def forward(self, ids, offsets):
        return self.head(self.embedding(ids, offsets))


def report(name, truth, predicted, inference_ms, texts):
    errors = [
        {"text": text, "true_label": actual, "predicted_label": str(guess)}
        for text, actual, guess in zip(texts, truth, predicted)
        if actual != guess
    ]

    return {
        "model": name,
        "accuracy": round(float(accuracy_score(truth, predicted)), 3),
        "macro_f1": round(float(f1_score(truth, predicted, average="macro")), 3),
        "confusion": confusion_matrix(truth, predicted, labels=LABELS).tolist(),
        "test_size": len(truth),
        "inference_ms": round(inference_ms, 1),
        "errors": errors,
    }


@lru_cache(maxsize=1)
def experiment():
    # Krok 1: opinie BEZ powtarzalnych koncowek, ten sam podzial dla 3 metod
    texts, labels = load("sentiment", strip_cues=True)
    x_train, x_test, y_train, y_test = train_test_split(
        texts, labels, test_size=.25, random_state=42, stratify=labels
    )

    # ---------- 1. Naive Bayes ----------
    vectorizer = TfidfVectorizer(ngram_range=(1, 2))
    train_tfidf = vectorizer.fit_transform(x_train)     # slownik tylko z train
    test_tfidf = vectorizer.transform(x_test)

    bayes = MultinomialNB().fit(train_tfidf, y_train)

    started = perf_counter()
    bayes_pred = bayes.predict(test_tfidf)
    bayes_report = report("Naive Bayes", y_test, bayes_pred,
                          (perf_counter() - started) * 1000, x_test)

    # ---------- 2. Mala siec PyTorch ----------
    torch.manual_seed(42)

    # Slownik powstaje wylacznie z treningu; id 0 = nieznane slowo
    tokens = sorted({token for text in x_train
                     for token in TOKEN_RE.findall(text.lower())})
    vocabulary = {token: i + 1 for i, token in enumerate(tokens)}

    net = ReviewNet(len(vocabulary) + 1)
    optimizer = torch.optim.Adam(net.parameters(), lr=.01)
    loss_fn = torch.nn.CrossEntropyLoss()

    train_batch = batches(x_train, vocabulary)
    test_batch = batches(x_test, vocabulary)
    targets = torch.tensor([LABELS.index(label) for label in y_train])

    for _ in range(60):                 # 60 epok
        optimizer.zero_grad()           # usun stare gradienty
        loss = loss_fn(net(*train_batch), targets)
        loss.backward()                 # policz nowe gradienty
        optimizer.step()                # zaktualizuj wagi

    net.eval()
    started = perf_counter()
    with torch.no_grad():
        net_pred = [LABELS[i] for i in net(*test_batch).argmax(1).tolist()]
    net_report = report("EmbeddingBag PyTorch", y_test, net_pred,
                        (perf_counter() - started) * 1000, x_test)

    # ---------- 3. Zamrozony MiniLM + Logistic Regression ----------
    encoder, _ = semantic_index()       # ten sam model co w Lab 7

    # Encoder tylko liczy wektory (384 liczby) - jego wag nie zmieniamy
    train_vectors = encoder.encode_document(x_train, normalize_embeddings=True)
    head = LogisticRegression(max_iter=1000).fit(train_vectors, y_train)

    started = perf_counter()
    test_vectors = encoder.encode_document(x_test, normalize_embeddings=True)
    transformer_pred = head.predict(test_vectors)
    transformer_report = report("MiniLM + LR", y_test, transformer_pred,
                                (perf_counter() - started) * 1000, x_test)

    return {
        "reports": [bayes_report, net_report, transformer_report],
        "models": (vectorizer, bayes, net, vocabulary, encoder, head),
    }


def predict(text):
    """Ta sama opinia do trzech modeli."""
    vectorizer, bayes, net, vocabulary, encoder, head = experiment()["models"]

    sparse = vectorizer.transform([text])

    with torch.no_grad():
        net_probabilities = net(*batches([text], vocabulary)).softmax(1)[0].tolist()

    vector = encoder.encode_document([text], normalize_embeddings=True)

    def decision(classes, probabilities):
        best = int(np.argmax(probabilities))
        return {"label": str(classes[best]),
                "score": round(float(probabilities[best]), 3)}

    return {
        "Naive Bayes": decision(bayes.classes_, bayes.predict_proba(sparse)[0]),
        "EmbeddingBag PyTorch": decision(LABELS, net_probabilities),
        "MiniLM + LR": decision(head.classes_, head.predict_proba(vector)[0]),
    }


if __name__ == "__main__":
    print(f"EMBEDDING_DIM = {EMBEDDING_DIM}")

    for row in experiment()["reports"]:
        print(f"\n{row['model']}: accuracy={row['accuracy']}  "
              f"macro_f1={row['macro_f1']}  test_size={row['test_size']}  "
              f"inference_ms={row['inference_ms']}")
        print(f"    macierz pomylek {LABELS}: {row['confusion']}")
        for error in row["errors"]:
            print(f"    pomylka: {error}")

    print()
    for text in ("Bateria szybko się wyczerpuje", "Obsługa była szybka i uprzejma"):
        print(text, "->", predict(text))
