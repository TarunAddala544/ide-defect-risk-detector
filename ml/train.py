import pandas as pd
from sklearn.model_selection import train_test_split
from sklearn.linear_model import LogisticRegression
from joblib import dump

# Load tiny sample dataset (replace with PROMISE/real data later)
df = pd.read_csv("data/sample.csv")  # columns: loc, avg_line_len, keywords, braces, nesting_hint, label

feature_cols = ["loc","avg_line_len","keywords","braces","nesting_hint"]
X = df[feature_cols]
y = df["label"]

Xtr, Xte, ytr, yte = train_test_split(X, y, stratify=y, test_size=0.2, random_state=42)

# Lightweight model: tiny, fast, low memory
clf = LogisticRegression(max_iter=200)
clf.fit(Xtr, ytr)

print("Train accuracy:", clf.score(Xtr, ytr))
print("Test  accuracy:", clf.score(Xte, yte))

dump(clf, "model.joblib")
print("Saved model to model.joblib")
