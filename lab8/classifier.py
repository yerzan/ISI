"""LAB 8 - klasyfikacja tekstu: dwa zbiory, trzy klasyfikatory.

Zadania:
    spam      - emails.csv  (spam / ham)
    sentiment - reviews.csv (positive / neutral / negative)

Uruchom: python classifier.py
"""
import csv
from pathlib import Path

from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import accuracy_score, confusion_matrix, f1_score
from sklearn.model_selection import train_test_split
from sklearn.naive_bayes import MultinomialNB
from sklearn.pipeline import make_pipeline
from sklearn.svm import LinearSVC

ROOT = Path(__file__).resolve().parent
FILES = {
    "sentiment": ROOT / "reviews.csv",
    "spam": ROOT / "emails.csv",
}


def load(task, strip_cues=False):
    """Wczytuje teksty i etykiety.

    strip_cues=True ucina opinie po pierwszej kropce,
    czyli usuwa powtarzalne koncowki typu "Polecam ten zakup".
    """
    with FILES[task].open(encoding="utf-8", newline="") as file:
        rows = list(csv.DictReader(file))

    texts = []
    for row in rows:
        text = row["text"]
        if strip_cues and task == "sentiment":
            text = text.split(".", 1)[0]
        texts.append(text)

    labels = [row["label"] for row in rows]

    return texts, labels


def train(task, strip_cues=False):
    texts, labels = load(task, strip_cues)

    # Krok 1: podzial PRZED uczeniem slownika.
    # 25% na test, stratify zachowuje proporcje klas.
    x_train, x_test, y_train, y_test = train_test_split(
        texts, labels, test_size=0.25, random_state=42, stratify=labels
    )

    estimators = {
        "Naive Bayes": MultinomialNB(),
        "Logistic Regression": LogisticRegression(max_iter=1000),
        "Linear SVM": LinearSVC(),
    }

    classes = sorted(set(labels))
    fitted = {}
    report = []

    for name, estimator in estimators.items():
        # Krok 2: Pipeline uczy TF-IDF tylko na czesci treningowej.
        # ngram_range=(1, 2) -> pojedyncze slowa i pary slow (np. "nie polecam")
        model = make_pipeline(TfidfVectorizer(ngram_range=(1, 2)), estimator)
        model.fit(x_train, y_train)
        predicted = model.predict(x_test)

        fitted[name] = model

        # Pomylki: tekst, prawdziwa klasa, przewidywanie
        errors = [
            {"text": text, "true_label": truth, "predicted_label": str(guess)}
            for text, truth, guess in zip(x_test, y_test, predicted)
            if truth != guess
        ]

        report.append({
            "model": name,
            "accuracy": round(float(accuracy_score(y_test, predicted)), 3),
            "macro_f1": round(float(f1_score(y_test, predicted, average="macro")), 3),
            # wiersze = prawdziwa klasa, kolumny = klasa przewidziana
            "confusion": confusion_matrix(y_test, predicted, labels=classes).tolist(),
            "labels": classes,
            "test_size": len(y_test),
            "errors": errors,
        })

    return fitted, report


# Modele uczymy raz, przy imporcie
models = {}
reports = {}
for task in FILES:
    models[task], reports[task] = train(task)


def classify(task, text):
    """Klasyfikuje jeden tekst regresja logistyczna."""
    model = models[task]["Logistic Regression"]
    probabilities = model.predict_proba([text])[0]
    winner = int(probabilities.argmax())

    return {
        "task": task,
        "label": str(model.classes_[winner]),
        "probability_estimate": round(float(probabilities[winner]), 3),
        "model": "Logistic Regression",
    }


def print_report(title, report):
    print(f"\n=== {title} ===")
    for row in report:
        print(f"{row['model']:20s} accuracy={row['accuracy']}  "
              f"macro_f1={row['macro_f1']}  test_size={row['test_size']}")
        print(f"    etykiety: {row['labels']}")
        print(f"    macierz pomylek: {row['confusion']}")
        for error in row["errors"]:
            print(f"    pomylka: {error}")


if __name__ == "__main__":
    for task in FILES:
        print_report(task, reports[task])

    print()
    print(classify("sentiment", "Obsługa była szybka i uprzejma"))
    print(classify("spam", "Kliknij link i podaj hasło"))

    # Najwazniejszy eksperyment: te same opinie bez powtarzalnych koncowek
    _, without_cues = train("sentiment", strip_cues=True)
    print_report("sentiment bez powtarzalnych koncowek", without_cues)
