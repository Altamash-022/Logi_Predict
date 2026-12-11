import pandas as pd

# Load dataset
df = pd.read_csv(
    "dataset/raw/shipments_india_synthetic_5000.csv"
)

# Convert dates
df["planned_eta"] = pd.to_datetime(
    df["planned_eta"], errors="coerce"
)

df["actual_eta"] = pd.to_datetime(
    df["actual_eta"], errors="coerce"
)

# Calculate delivery delay
df["calculated_delay_hours"] = (
    (df["actual_eta"] - df["planned_eta"])
    .dt.total_seconds() / 3600
).round(2)

# Compare original and calculated delay
df["delay_difference"] = (
    df["delay_hours"] - df["calculated_delay_hours"]
).abs().round(4)

print("\n--- TARGET VALIDATION ---")
print("Total records:", len(df))
print("Invalid dates:",
      df["calculated_delay_hours"].isna().sum())
print("Mismatched records:",
      (df["delay_difference"] > 0.01).sum())

print("\n--- DELIVERY STATUS ---")
print("Early deliveries:",
      (df["calculated_delay_hours"] < 0).sum())
print("On-time deliveries:",
      (df["calculated_delay_hours"] == 0).sum())
print("Late deliveries:",
      (df["calculated_delay_hours"] > 0).sum())

print("\n--- TARGET STATISTICS ---")
print(df["calculated_delay_hours"].describe())