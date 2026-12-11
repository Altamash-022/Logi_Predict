
import pandas as pd
from pathlib import Path

from sklearn.compose import ColumnTransformer
from sklearn.preprocessing import OneHotEncoder
from sklearn.impute import SimpleImputer
from sklearn.pipeline import Pipeline

from features import (
    prepare_features,
    CATEGORICAL_FEATURES,
    NUMERIC_FEATURES
)

# Project directory
BASE_DIR = Path(__file__).resolve().parent.parent

# Load dataset
df = pd.read_csv(
    BASE_DIR / "dataset/raw/shipments_india_synthetic_5000.csv"
)

# Convert datetime columns
for col in ["shipment_created_at", "actual_eta"]:
    df[col] = pd.to_datetime(df[col], errors="coerce")

df = df.dropna(subset=[
    "shipment_created_at", "actual_eta", "delay_hours"
])

# Sort chronologically
df = df.sort_values(
    "shipment_created_at"
).reset_index(drop=True)

# Chronological split
split_index = int(len(df) * 0.8)

train = df.iloc[:split_index].copy()
test = df.iloc[split_index:].copy()

# Prevent future outcome leakage
cutoff = test["shipment_created_at"].min()
train = train[train["actual_eta"] < cutoff]

X_train = prepare_features(train)
X_test = prepare_features(test)

# Numerical preprocessing
numeric_pipeline = Pipeline([
    ("imputer", SimpleImputer(strategy="median"))
])

# Categorical preprocessing
categorical_pipeline = Pipeline([
    ("imputer", SimpleImputer(strategy="most_frequent")),
    ("encoder", OneHotEncoder(handle_unknown="ignore"))
])

# Combine preprocessing pipelines
preprocessor = ColumnTransformer([
    ("numeric", numeric_pipeline, NUMERIC_FEATURES),
    ("categorical", categorical_pipeline, CATEGORICAL_FEATURES)
])

# Learn preprocessing from training data only
X_train_processed = preprocessor.fit_transform(X_train)

# Transform testing data
X_test_processed = preprocessor.transform(X_test)

print("\n--- DATA PREPROCESSING ---")

print("Original training shape:", X_train.shape)
print("Original testing shape:", X_test.shape)

print("Processed training shape:", X_train_processed.shape)
print("Processed testing shape:", X_test_processed.shape)

print("\n--- ENCODED FEATURES ---")

for feature in preprocessor.get_feature_names_out():
    print(feature)

print("\nData preprocessing completed successfully!")
