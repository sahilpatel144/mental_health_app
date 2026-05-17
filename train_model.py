import pandas as pd
import numpy as np
import pickle
from sklearn.model_selection import train_test_split
from sklearn.ensemble import RandomForestClassifier

# ------------------ SAMPLE DATA ------------------
# Replace this with your real dataset if available

data = {
    "hama_score": np.random.randint(0, 56, 200),
    "hamd_score": np.random.randint(0, 52, 200),
    "ybocs_score": np.random.randint(0, 40, 200),
    "sss_score": np.random.randint(0, 32, 200),
}

df = pd.DataFrame(data)

# Target (example: overall mental risk)
df["target"] = (
    (df["hama_score"] > 20) |
    (df["hamd_score"] > 15) |
    (df["ybocs_score"] > 15) |
    (df["sss_score"] > 10)
).astype(int)

# ------------------ TRAIN MODEL ------------------

X = df[["hama_score", "hamd_score", "ybocs_score", "sss_score"]]
y = df["target"]

X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2)

model = RandomForestClassifier()
model.fit(X_train, y_train)

# ------------------ SAVE MODEL ------------------

pickle.dump(model, open("model.pkl", "wb"))

print("Model trained and saved as model.pkl")