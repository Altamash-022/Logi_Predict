import pandas as pd

# Load original dataset
df = pd.read_csv(
    "dataset/raw/shipments_india_synthetic_5000.csv"
)

# Display dataset information
print("\n--- DATASET INFORMATION ---")
df.info()

# Check missing values
print("\n--- MISSING VALUES ---")
print(df.isnull().sum())

# Check duplicate rows
print("\n--- DUPLICATE ROWS ---")
print(df.duplicated().sum())

# Check duplicate shipment IDs
print("\n--- DUPLICATE SHIPMENT IDs ---")
print(df["shipment_id"].duplicated().sum())

# Display numerical statistics
print("\n--- STATISTICAL SUMMARY ---")
print(df.describe())