# ============================================
# train_model.py (Smooth Probability Version)
# ============================================

import numpy as np
from sklearn.linear_model import LogisticRegression
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import StandardScaler
from sklearn.pipeline import Pipeline
from sklearn.metrics import accuracy_score
from joblib import dump

np.random.seed(42)
n_samples = 2000

# -------------------------------
# Feature generation
# -------------------------------
loc = np.random.randint(5, 400, size=n_samples)
avg_line_len = np.random.uniform(10, 150, size=n_samples)
keywords = np.random.randint(0, 50, size=n_samples)
braces = np.random.randint(0, 35, size=n_samples)
nesting_hint = np.random.randint(0, 25, size=n_samples)

X = np.column_stack([loc, avg_line_len, keywords, braces, nesting_hint])

# -------------------------------
# Complexity-based continuous probability
# -------------------------------
# Generate a smooth underlying risk curve
complexity = (
    0.01 * loc +
    0.07 * keywords +
    0.1 * braces +
    0.12 * nesting_hint +
    np.random.normal(0, 1.5, n_samples)
)

# Smoothly map complexity → probability using sigmoid
prob = 1 / (1 + np.exp(-(complexity - np.mean(complexity)) / 5))

# Binary labels (but the logistic model learns from probabilities)
y = (prob > np.random.uniform(0.3, 0.7, size=n_samples)).astype(int)

# -------------------------------
# Split + model pipeline
# -------------------------------
X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)

clf = Pipeline([
    ("scaler", StandardScaler()),
    ("logreg", LogisticRegression(max_iter=1000))
])
clf.fit(X_train, y_train)

# -------------------------------
# Evaluation
# -------------------------------
y_pred = clf.predict(X_test)
acc = accuracy_score(y_test, y_pred)
print(f"✅ Model trained successfully — Accuracy: {acc*100:.2f}%")

# -------------------------------
# Save model
# -------------------------------
dump(clf, "model.joblib")
print("💾 model.joblib saved successfully!")
