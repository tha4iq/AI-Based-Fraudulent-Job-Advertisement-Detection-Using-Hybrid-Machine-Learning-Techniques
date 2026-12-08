"""Train TF-IDF + Logistic Regression and report precision, recall, F1 and a confusion matrix.

Real data (recommended): the public EMSCAD "Fake Job Postings" CSV (Vidros et al., 2017; also on Kaggle).
    python train.py --data fake_job_postings.csv
Pipeline smoke test only (tiny synthetic data, meaningless metrics):
    python train.py --demo
"""
import argparse, json
from pathlib import Path
import joblib
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import classification_report, confusion_matrix, precision_recall_fscore_support
from sklearn.model_selection import train_test_split
from sklearn.pipeline import Pipeline

OUT = Path(__file__).parent
TEXT_COLS = ["title", "company_profile", "description", "requirements", "benefits"]


def load_csv(path, label_col):
    import pandas as pd
    df = pd.read_csv(path)
    cols = [c for c in TEXT_COLS if c in df.columns]
    if not cols or label_col not in df.columns:
        raise SystemExit(f"CSV needs a '{label_col}' column and some of {TEXT_COLS}")
    texts = df[cols].fillna("").astype(str).agg(" ".join, axis=1).tolist()
    return texts, df[label_col].astype(int).tolist()


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--data", help="CSV with text columns and a 0/1 label")
    ap.add_argument("--label", default="fraudulent")
    ap.add_argument("--demo", action="store_true", help="use tiny synthetic data (pipeline test only)")
    a = ap.parse_args()
    if a.demo:
        import demo_data
        X, y = demo_data.load()
        print("WARNING: demo data only. Metrics below are not meaningful.")
    elif a.data:
        X, y = load_csv(a.data, a.label)
    else:
        raise SystemExit("Give --data FILE.csv or --demo")

    Xtr, Xte, ytr, yte = train_test_split(X, y, test_size=0.2, stratify=y, random_state=42)
    model = Pipeline([
        ("tfidf", TfidfVectorizer(lowercase=True, stop_words="english", ngram_range=(1, 2),
                                  min_df=2 if len(X) > 500 else 1, sublinear_tf=True)),
        ("clf", LogisticRegression(class_weight="balanced", max_iter=1000)),
    ])
    model.fit(Xtr, ytr)
    pred = model.predict(Xte)
    p, r, f, _ = precision_recall_fscore_support(yte, pred, average="binary", zero_division=0)
    cm = confusion_matrix(yte, pred, labels=[0, 1]).tolist()
    print(classification_report(yte, pred, zero_division=0))
    print("Confusion matrix [[TN, FP], [FN, TP]]:", cm)
    metrics = {"demo_data": bool(a.demo), "train_size": len(Xtr), "test_size": len(Xte),
               "precision": round(p, 4), "recall": round(r, 4), "f1": round(f, 4), "confusion_matrix": cm}
    (OUT / "metrics.json").write_text(json.dumps(metrics, indent=2))
    joblib.dump(model, OUT / "model.joblib")
    print("Saved model.joblib and metrics.json")


if __name__ == "__main__":
    main()
