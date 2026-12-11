import pandas as pd

# Load original dataset
df = pd.read_csv(
    "dataset/raw/shipments_india_synthetic_5000.csv"
)

# Date columns
date_columns = [
    "shipment_created_at",
    "planned_eta",
    "actual_eta"
]

# Convert strings to datetime
for col in date_columns:
    df[col] = pd.to_datetime(
        df[col], errors="coerce"
    )

# Check converted data types
print("\n--- DATETIME CONVERSION ---")
print(df[date_columns].dtypes)

# Check invalid dates
print("\n--- INVALID DATES ---")
print(df[date_columns].isnull().sum())

# Numerical validation
print("\n--- INVALID DISTANCE ---")
print((df["distance_km"] <= 0).sum())

print("\n--- INVALID PROCESSING HOURS ---")
print((df["warehouse_processing_hours"] < 0).sum())

# Validate shipment timeline
print("\n--- INVALID PLANNED ETA ---")
print(
    (df["planned_eta"] <
     df["shipment_created_at"]).sum()
)

print("\n--- INVALID ACTUAL ETA ---")
print(
    (df["actual_eta"] <
     df["shipment_created_at"]).sum()
)

# Display numerical summary
print("\n--- NUMERICAL SUMMARY ---")
print(df.describe().to_string())