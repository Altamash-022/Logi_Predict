
import pandas as pd
from pathlib import Path
from features import prepare_features

# Project directory
BASE_DIR = Path(__file__).resolve().parent.parent

# Load dataset
df = pd.read_csv(
    BASE_DIR / "dataset/raw/shipments_india_synthetic_5000.csv"
)

# Convert datetime
df["shipment_created_at"] = pd.to_datetime(
    df["shipment_created_at"],
    errors="coerce"
)

# Remove invalid dates and targets
df = df.dropna(
    subset=["shipment_created_at", "delay_hours"]
)

# Sort chronologically
df = df.sort_values(
    "shipment_created_at"
).reset_index(drop=True)

# Prepare input features
X = prepare_features(df)

# Select target variable
y = df["delay_hours"]

# Calculate split position
split_index = int(len(df) * 0.8)

# Training dataset
X_train = X.iloc[:split_index]
y_train = y.iloc[:split_index]

# Testing dataset
X_test = X.iloc[split_index:]
y_test = y.iloc[split_index:]

# Display results
print("\n--- TRAIN TEST SPLIT ---")

print("Total records:", len(df))
print("Training records:", len(X_train))
print("Testing records:", len(X_test))

print("\n--- DATASET SHAPES ---")

print("X_train:", X_train.shape)
print("X_test:", X_test.shape)
print("y_train:", y_train.shape)
print("y_test:", y_test.shape)

print("\n--- TRAINING PERIOD ---")
print(df["shipment_created_at"].iloc[:split_index].min())
print(df["shipment_created_at"].iloc[:split_index].max())

print("\n--- TESTING PERIOD ---")
print(df["shipment_created_at"].iloc[split_index:].min())
print(df["shipment_created_at"].iloc[split_index:].max())

print("\nTrain-test split completed successfully!")
