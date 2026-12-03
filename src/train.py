"""Trains both TF-IDF models and saves them in models/.

    python -m src.train
"""
from pathlib import Path

import joblib
import pandas as pd
from sklearn.compose import ColumnTransformer  # noqa: F401  (kept for easy extension)
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import accuracy_score, classification_report, confusion_matrix
from sklearn.model_selection import train_test_split
from sklearn.pipeline import FeatureUnion, Pipeline
from sklearn.preprocessing import FunctionTransformer, StandardScaler

from src.features import host_only, url_features, url_text

ROOT = Path(__file__).resolve().parent.parent
DATA, MODELS, OUT = ROOT / "data", ROOT / "models", ROOT / "outputs"


def message_pipeline():
    return Pipeline([
        ("tfidf", TfidfVectorizer(lowercase=True, ngram_range=(1, 2), min_df=2, sublinear_tf=True,
                                  token_pattern=r"(?u)\b\w[\w']+\b")),
        ("clf", LogisticRegression(max_iter=1000, C=5.0, class_weight="balanced")),
    ])


def url_pipeline():
    return Pipeline([
        ("features", FeatureUnion([
            ("tfidf_chars", TfidfVectorizer(analyzer="char_wb", ngram_range=(3, 5), min_df=2, sublinear_tf=True,
                                            preprocessor=url_text)),
            ("hand", Pipeline([("f", FunctionTransformer(url_features)), ("s", StandardScaler())])),
        ])),
        ("clf", LogisticRegression(max_iter=2000, C=3.0, class_weight="balanced")),
    ])


def add_bare_benign_hosts(X, y, frac=0.5, seed=7):
    """Real datasets show safe sites mostly WITH long paths and bad ones often as bare domains.
    Adding bare-domain versions of safe URLs stops the model from learning 'short URL = bad'."""
    hosts = X[y == 0].sample(frac=frac, random_state=seed).map(host_only)
    hosts = hosts[hosts.str.contains(".", regex=False)].drop_duplicates()
    X2 = pd.concat([X, hosts], ignore_index=True)
    y2 = pd.concat([y, pd.Series([0] * len(hosts))], ignore_index=True)
    return X2, y2


def _fit_eval(name, pipe, X, y, augment=None):
    Xtr, Xte, ytr, yte = train_test_split(X, y, test_size=0.2, random_state=7, stratify=y)
    Xa, ya = augment(Xtr, ytr) if augment else (Xtr, ytr)
    pipe.fit(Xa, ya)
    pred = pipe.predict(Xte)
    report = (f"=== {name} model ===\nrows: {len(X)}  (train {len(Xtr)}, test {len(Xte)})\n"
              f"accuracy: {accuracy_score(yte, pred):.3f}\n"
              f"confusion matrix [[TN FP],[FN TP]]: {confusion_matrix(yte, pred).tolist()}\n"
              f"{classification_report(yte, pred, target_names=['safe', 'scam'], digits=3)}\n")
    Xf, yf = augment(X, y) if augment else (X, y)
    pipe.fit(Xf, yf)  # final model uses all data
    return pipe, report


def train_all():
    MODELS.mkdir(exist_ok=True)
    OUT.mkdir(exist_ok=True)
    msgs = pd.read_csv(DATA / "messages.csv").dropna()
    urls = pd.read_csv(DATA / "urls.csv").dropna()
    mpipe, r1 = _fit_eval("message", message_pipeline(), msgs["text"].astype(str), msgs["label"])
    upipe, r2 = _fit_eval("url", url_pipeline(), urls["url"].astype(str), urls["label"], augment=add_bare_benign_hosts)
    joblib.dump(mpipe, MODELS / "message_model.joblib")
    joblib.dump(upipe, MODELS / "url_model.joblib")
    (OUT / "metrics.txt").write_text(r1 + "\n" + r2, encoding="utf-8")
    print(r1 + r2)


if __name__ == "__main__":
    train_all()
