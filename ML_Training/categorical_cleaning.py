import pandas as pd

# Load original dataset
df = pd.read_csv(
    "dataset/raw/shipments_india_synthetic_5000.csv"
)

# Categorical columns
columns = [
    "origin",
    "destination",
    "carrier",
    "weather_condition"
]

# Check original values
print("\n--- BEFORE CLEANING ---")

for col in columns:
    print(f"\n{col}:")
    print(df[col].value_counts())

# Clean categorical values
for col in columns:
    df[col] = df[col].str.strip()

# Check cleaned values
print("\n--- AFTER CLEANING ---")

for col in columns:
    print(f"\n{col}:")
    print(df[col].value_counts())

# Check empty strings
print("\n--- EMPTY VALUES ---")
print((df[columns] == "").sum())