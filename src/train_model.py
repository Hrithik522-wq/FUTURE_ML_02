import json
import os

import joblib
import matplotlib.pyplot as plt
import pandas as pd
import seaborn as sns
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics import accuracy_score, classification_report, confusion_matrix
from sklearn.model_selection import GridSearchCV, train_test_split
from sklearn.svm import LinearSVC

from src.config import (
    CV_FOLDS,
    DATA_PATH,
    MAX_FEATURES,
    METRICS_PATH,
    MODELS_DIR,
    OUTPUT_DIR,
    RANDOM_STATE,
    TEST_SIZE,
)
from src.utils import clean_text

def train():
    os.makedirs(MODELS_DIR, exist_ok=True)
    os.makedirs(OUTPUT_DIR, exist_ok=True)

    print(f"Loading data from {DATA_PATH}...")
    df = pd.read_csv(DATA_PATH)

    required_cols = ["Ticket Subject", "Ticket Description", "Ticket Type", "Ticket Priority"]
    for col in required_cols:
        if col not in df.columns:
            raise ValueError(f"Missing required column: {col}")

    print("Preprocessing text...")
    subject = df["Ticket Subject"].fillna("").astype(str).apply(clean_text)
    description = df["Ticket Description"].fillna("").astype(str).apply(clean_text)
    df["combined_text"] = subject + " " + description
    df = df[df["combined_text"].str.strip().str.len() > 0].copy()

    X_train_text, X_test_text, y_train_cat, y_test_cat, y_train_prio, y_test_prio = train_test_split(
        df["combined_text"],
        df["Ticket Subject"],
        df["Ticket Priority"],
        test_size=TEST_SIZE,
        random_state=RANDOM_STATE,
        stratify=df["Ticket Subject"],
    )

    tfidf = TfidfVectorizer(
        max_features=MAX_FEATURES,
        ngram_range=(1, 2),
        min_df=2,
        max_df=0.95,
        sublinear_tf=True,
    )
    X_train = tfidf.fit_transform(X_train_text)
    X_test = tfidf.transform(X_test_text)

    cat_grid = {
        "C": [0.5, 1.0, 2.0, 4.0],
        "class_weight": [None, "balanced"],
        "loss": ["squared_hinge"],
    }
    prio_grid = {
        "C": [0.5, 1.0, 2.0, 4.0],
        "class_weight": [None, "balanced"],
        "loss": ["squared_hinge"],
    }

    print("Tuning Category classifier (LinearSVC + GridSearchCV)...")
    cat_search = GridSearchCV(
        estimator=LinearSVC(max_iter=5000, random_state=RANDOM_STATE),
        param_grid=cat_grid,
        cv=CV_FOLDS,
        n_jobs=-1,
        scoring="f1_weighted",
        verbose=0,
    )
    cat_search.fit(X_train, y_train_cat)
    cat_model = cat_search.best_estimator_
    y_pred_cat = cat_model.predict(X_test)

    print("Tuning Priority classifier (LinearSVC + GridSearchCV)...")
    prio_search = GridSearchCV(
        estimator=LinearSVC(max_iter=5000, random_state=RANDOM_STATE),
        param_grid=prio_grid,
        cv=CV_FOLDS,
        n_jobs=-1,
        scoring="f1_weighted",
        verbose=0,
    )
    prio_search.fit(X_train, y_train_prio)
    prio_model = prio_search.best_estimator_
    y_pred_prio = prio_model.predict(X_test)

    cat_report = classification_report(y_test_cat, y_pred_cat, output_dict=True)
    prio_report = classification_report(y_test_prio, y_pred_prio, output_dict=True)
    cat_labels = sorted(y_test_cat.unique().tolist())
    prio_labels = sorted(y_test_prio.unique().tolist())
    cat_cm = confusion_matrix(y_test_cat, y_pred_cat, labels=cat_labels)
    prio_cm = confusion_matrix(y_test_prio, y_pred_prio, labels=prio_labels)

    results = {}
    results["category"] = {
        "accuracy": accuracy_score(y_test_cat, y_pred_cat),
        "report": cat_report,
        "best_params": cat_search.best_params_,
    }
    results["priority"] = {
        "accuracy": accuracy_score(y_test_prio, y_pred_prio),
        "report": prio_report,
        "best_params": prio_search.best_params_,
    }

    print("Saving models...")
    joblib.dump(tfidf, os.path.join(MODELS_DIR, "tfidf_vectorizer.joblib"))
    joblib.dump(cat_model, os.path.join(MODELS_DIR, "category_model.joblib"))
    joblib.dump(prio_model, os.path.join(MODELS_DIR, "priority_model.joblib"))

    with open(METRICS_PATH, "w", encoding="utf-8") as f:
        json.dump(results, f, indent=4)

    pd.DataFrame(cat_report).transpose().to_csv(
        os.path.join(OUTPUT_DIR, "category_classification_report.csv"), index=True
    )
    pd.DataFrame(prio_report).transpose().to_csv(
        os.path.join(OUTPUT_DIR, "priority_classification_report.csv"), index=True
    )
    pd.DataFrame(cat_cm, index=cat_labels, columns=cat_labels).to_csv(
        os.path.join(OUTPUT_DIR, "category_confusion_matrix.csv"), index=True
    )
    pd.DataFrame(prio_cm, index=prio_labels, columns=prio_labels).to_csv(
        os.path.join(OUTPUT_DIR, "priority_confusion_matrix.csv"), index=True
    )

    plt.figure(figsize=(8, 6))
    sns.heatmap(cat_cm, annot=True, fmt="d", cmap="Blues", xticklabels=cat_labels, yticklabels=cat_labels)
    plt.title("Category Confusion Matrix")
    plt.xlabel("Predicted")
    plt.ylabel("Actual")
    plt.tight_layout()
    plt.savefig(os.path.join(OUTPUT_DIR, "category_confusion_matrix.png"), dpi=200)
    plt.close()

    plt.figure(figsize=(6, 5))
    sns.heatmap(
        prio_cm,
        annot=True,
        fmt="d",
        cmap="Greens",
        xticklabels=prio_labels,
        yticklabels=prio_labels,
    )
    plt.title("Priority Confusion Matrix")
    plt.xlabel("Predicted")
    plt.ylabel("Actual")
    plt.tight_layout()
    plt.savefig(os.path.join(OUTPUT_DIR, "priority_confusion_matrix.png"), dpi=200)
    plt.close()

    print(f"Training complete. Metrics saved to {METRICS_PATH}")
    print(f"Category Accuracy: {results['category']['accuracy']:.2f}")
    print(f"Priority Accuracy: {results['priority']['accuracy']:.2f}")
    print(f"Artifacts saved to {OUTPUT_DIR}")

if __name__ == "__main__":
    train()
