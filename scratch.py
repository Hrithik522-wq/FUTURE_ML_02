import pandas as pd
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.svm import LinearSVC
from sklearn.model_selection import train_test_split
from sklearn.metrics import accuracy_score
from src.utils import clean_text

df = pd.read_csv("data/customer_support_tickets.csv")
subject = df["Ticket Subject"].fillna("").astype(str).apply(clean_text)
description = df["Ticket Description"].fillna("").astype(str).apply(clean_text)
df["combined_text"] = subject + " " + description
df = df[df["combined_text"].str.strip().str.len() > 0].copy()

X_train_text, X_test_text, y_train_type, y_test_type, y_train_sub, y_test_sub = train_test_split(
    df["combined_text"],
    df["Ticket Type"],
    df["Ticket Subject"],
    test_size=0.2,
    random_state=42
)

tfidf = TfidfVectorizer(max_features=8000, ngram_range=(1, 2), min_df=2, max_df=0.95, sublinear_tf=True)
X_train = tfidf.fit_transform(X_train_text)
X_test = tfidf.transform(X_test_text)

model_type = LinearSVC(max_iter=5000)
model_type.fit(X_train, y_train_type)
print("Accuracy on Ticket Type:", accuracy_score(y_test_type, model_type.predict(X_test)))

model_sub = LinearSVC(max_iter=5000)
model_sub.fit(X_train, y_train_sub)
print("Accuracy on Ticket Subject:", accuracy_score(y_test_sub, model_sub.predict(X_test)))
