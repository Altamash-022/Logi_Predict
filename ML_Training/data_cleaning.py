
# =====================================
# STEP 1: IMPORT REQUIRED LIBRARIES
# =====================================

import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns

import os
import warnings

warnings.filterwarnings("ignore")

print("Libraries imported successfully!")



# =====================================
# STEP 2: LOAD THE DATASET
# =====================================

# Load original CSV file
df = pd.read_csv(
    "dataset/raw/shipments_india_synthetic_5000.csv"
)

# Display success message
print("\nDataset loaded successfully!")

# Display first 5 records
print("\nFirst 5 Records:")
print(df.head())

# Display dataset dimensions
print("\nDataset Shape:")
print(df.shape)

# Display total rows and columns
print("\nTotal Rows:", df.shape[0])
print("Total Columns:", df.shape[1])



# =====================================
# STEP 3: UNDERSTAND THE DATASET
# =====================================

# 1. Display first 5 records
print("\n========== FIRST 5 RECORDS ==========")
print(df.head())

# 2. Display last 5 records
print("\n========== LAST 5 RECORDS ==========")
print(df.tail())

# 3. Display dataset information
print("\n========== DATASET INFORMATION ==========")
df.info()

# 4. Display statistical summary
print("\n========== STATISTICAL SUMMARY ==========")
print(df.describe())

# 5. Display all column names
print("\n========== COLUMN NAMES ==========")
print(df.columns.tolist())

# 6. Display dataset dimensions
print("\n========== DATASET DIMENSIONS ==========")
print("Total Rows:", df.shape[0])
print("Total Columns:", df.shape[1])

# 7. Display unique values in categorical columns
print("\n========== CATEGORICAL DATA ==========")

categorical_columns = [
    "origin",
    "destination",
    "carrier",
    "weather_condition"
]

for col in categorical_columns:
    print(f"\nUnique values in {col}:")
    print(df[col].unique())

print("\nDataset understanding completed!")



# =====================================
# STEP 4: CHECK MISSING VALUES
# =====================================

# 1. Check total missing values in each column
print("\n========== MISSING VALUES ==========")

missing_values = df.isnull().sum()

print(missing_values)


# 2. Calculate missing value percentage
print("\n========== MISSING VALUE PERCENTAGE ==========")

missing_percentage = (df.isnull().mean() * 100).round(2)

print(missing_percentage)


# 3. Create a missing value report
print("\n========== MISSING VALUE REPORT ==========")

missing_report = pd.DataFrame({
    "Missing_Count": missing_values,
    "Missing_Percentage": missing_percentage
})

print(missing_report)


# 4. Calculate total missing cells
total_missing = df.isnull().sum().sum()

print("\nTotal Missing Cells:", total_missing)


# 5. Check whether the dataset contains missing values
if total_missing == 0:
    print("\nNo missing values found!")
else:
    print("\nMissing values detected. Cleaning is required.")


print("\nMissing value analysis completed!")



# ==========================================
# STEP 5: REMOVE DUPLICATE RECORDS
# ==========================================

print("\n========== DUPLICATE RECORD ANALYSIS ==========")

# Check total duplicate rows
duplicate_count = df.duplicated().sum()

print("Total Duplicate Records:", duplicate_count)

# Display duplicate records
print("\n========== DUPLICATE RECORDS ==========")

duplicates = df[df.duplicated(keep=False)]

if duplicates.empty:
    print("No duplicate records found!")
else:
    print(duplicates.head(10))

# Remove exact duplicate rows
df = df.drop_duplicates()

# Check dataset after removing duplicates
print("\n========== AFTER REMOVING DUPLICATES ==========")

print("Rows Before Cleaning:", df.shape[0] + duplicate_count)
print("Rows After Cleaning:", df.shape[0])
print("Duplicates Remaining:", df.duplicated().sum())

print("\nDuplicate removal completed!")

df = df.drop_duplicates()
df[df["shipment_id"].duplicated(keep=False)]



# ==========================================
# STEP 6: CLEAN TEXT DATA
# ==========================================

print("\n========== TEXT DATA CLEANING ==========")

# Select text columns that need cleaning
text_columns = [
    "origin",
    "destination",
    "carrier",
    "weather_condition"
]

# Display values before cleaning
print("\nBefore Cleaning:")

for col in text_columns:
    print(f"\n{col}:")
    print(df[col].unique())

# Remove extra spaces and standardize text
for col in text_columns:
    df[col] = (
        df[col]
        .astype("string")
        .str.strip()
        .str.replace(r"\s+", " ", regex=True)
    )

# Standardize city and weather names
df["origin"] = df["origin"].str.title()
df["destination"] = df["destination"].str.title()
df["weather_condition"] = df["weather_condition"].str.title()

# Standardize carrier names
carrier_mapping = {
    "bluedart": "BlueDart",
    "delhivery": "Delhivery",
    "dtdc": "DTDC",
    "ecomexpress": "EcomExpress",
    "indiapost": "IndiaPost"
}

df["carrier"] = df["carrier"].str.lower().map(
    carrier_mapping
).fillna(df["carrier"])

# Display values after cleaning
print("\n========== AFTER TEXT CLEANING ==========")

for col in text_columns:
    print(f"\n{col}:")
    print(df[col].unique())

print("\nText data cleaning completed!")



# ==========================================
# STEP 7: CONVERT DATA TYPES
# ==========================================

print("\n========== DATA TYPES BEFORE CONVERSION ==========")

print(df.dtypes)

# 1. Convert shipment ID into string
df["shipment_id"] = df["shipment_id"].astype("string")

# 2. Convert date columns into datetime format
date_columns = [
    "shipment_created_at",
    "planned_eta",
    "actual_eta"
]

for col in date_columns:
    df[col] = pd.to_datetime(df[col], errors="coerce")

# 3. Convert numeric columns into numeric format
numeric_columns = [
    "distance_km",
    "warehouse_processing_hours",
    "historical_carrier_delay_avg",
    "delay_hours"
]

for col in numeric_columns:
    df[col] = pd.to_numeric(df[col], errors="coerce")

# 4. Display data types after conversion
print("\n========== DATA TYPES AFTER CONVERSION ==========")

print(df.dtypes)

# 5. Check invalid or unconvertible values
print("\n========== INVALID DATE VALUES ==========")

for col in date_columns:
    print(col, ":", df[col].isna().sum())

print("\n========== INVALID NUMERIC VALUES ==========")

for col in numeric_columns:
    print(col, ":", df[col].isna().sum())

print("\nData type conversion completed!")



# STEP 8: VALIDATE INCORRECT VALUES

print("\n========== DATA VALIDATION ==========")

# Check invalid distance
print("Invalid Distance:", (df["distance_km"] <= 0).sum())

# Check negative processing hours
print("Invalid Processing Hours:",
      (df["warehouse_processing_hours"] < 0).sum())

# Check suspicious dates
print("Suspicious Dates:",
      (df["shipment_created_at"] > df["planned_eta"]).sum())

# Check incorrect delay calculations
calculated_delay = (
    df["actual_eta"] - df["planned_eta"]
).dt.total_seconds() / 3600

print("Incorrect Delay:",
      ((df["delay_hours"] - calculated_delay).abs() > 0.01).sum())

# Check duplicate shipment IDs
print("Duplicate Shipment IDs:",
      df["shipment_id"].duplicated().sum())

print("\nData validation completed!")



# STEP 9: VALIDATE TARGET VARIABLE

print("\n========== TARGET VARIABLE VALIDATION ==========")

# Check missing values
print("Missing Values:", df["delay_hours"].isnull().sum())

# Check infinite values
print("Infinite Values:", np.isinf(df["delay_hours"].dropna()).sum())

# Check negative delays
print("Early Deliveries:", (df["delay_hours"] < 0).sum())

# Check zero delays
print("On-Time Deliveries:", (df["delay_hours"] == 0).sum())

# Check positive delays
print("Late Deliveries:", (df["delay_hours"] > 0).sum())

# Target statistics
print("\nTarget Statistics:")
print(df["delay_hours"].describe())

print("\nTarget validation completed!")


# STEP 10: CHECK OUTLIERS

print("\n========== OUTLIER DETECTION ==========")

columns = [
    "distance_km",
    "warehouse_processing_hours",
    "historical_carrier_delay_avg",
    "delay_hours"
]

for col in columns:
    Q1 = df[col].quantile(0.25)
    Q3 = df[col].quantile(0.75)
    IQR = Q3 - Q1

    lower = Q1 - 1.5 * IQR
    upper = Q3 + 1.5 * IQR

    outliers = ((df[col] < lower) | (df[col] > upper)).sum()

    print(f"{col}: {outliers} outliers")

print("\nOutlier detection completed!")

# STEP 11: CHECK CATEGORICAL CONSISTENCY

print("\n========== CATEGORICAL CONSISTENCY ==========")

columns = ["origin", "destination", "carrier", "weather_condition"]

for col in columns:
    print(f"\n{col}:")
    print(df[col].value_counts(dropna=False))

print("\nCategorical consistency check completed!")


# STEP 12: CHECK TARGET DISTRIBUTION

print("\n========== TARGET DISTRIBUTION ==========")

print("\nDelay Statistics:")
print(df["delay_hours"].describe())

print("\nDelivery Categories:")
print("Early:", (df["delay_hours"] < 0).sum())
print("On-Time:", (df["delay_hours"] == 0).sum())
print("Late:", (df["delay_hours"] > 0).sum())

# Plot target distribution
plt.figure(figsize=(8, 5))
sns.histplot(df["delay_hours"].dropna(), bins=30, kde=True)
plt.title("Distribution of Delivery Delay Hours")
plt.xlabel("Delay Hours")
plt.ylabel("Number of Shipments")
plt.show()

print("\nTarget distribution check completed!")



# ==========================================
# SUPPLY CHAIN DELIVERY PREDICTOR
# FINAL DATA CLEANING SCRIPT
# ==========================================

import pandas as pd
import numpy as np
import os
import warnings

warnings.filterwarnings("ignore")

# STEP 1: LOAD DATASET
df = pd.read_csv("dataset/raw/shipments_india_synthetic_5000.csv")

print("Original Dataset Shape:", df.shape)

# STEP 2: REMOVE DUPLICATES
df = df.drop_duplicates()

# STEP 3: CLEAN CATEGORICAL DATA
text_columns = ["origin", "destination", "carrier", "weather_condition"]

for col in text_columns:
    df[col] = (
        df[col].astype("string")
        .str.strip()
        .str.replace(r"\s+", " ", regex=True)
    )

df["origin"] = df["origin"].str.title()
df["destination"] = df["destination"].str.title()
df["weather_condition"] = df["weather_condition"].str.title()

carrier_mapping = {
    "bluedart": "BlueDart",
    "delhivery": "Delhivery",
    "dtdc": "DTDC",
    "ecomexpress": "EcomExpress",
    "indiapost": "IndiaPost"
}

df["carrier"] = (
    df["carrier"].str.lower().map(carrier_mapping)
    .fillna(df["carrier"])
)

# STEP 4: CONVERT DATA TYPES
df["shipment_id"] = df["shipment_id"].astype("string")

date_columns = [
    "shipment_created_at", "planned_eta", "actual_eta"
]

for col in date_columns:
    df[col] = pd.to_datetime(df[col], errors="coerce")

numeric_columns = [
    "distance_km",
    "warehouse_processing_hours",
    "historical_carrier_delay_avg",
    "delay_hours"
]

for col in numeric_columns:
    df[col] = pd.to_numeric(df[col], errors="coerce")

# STEP 5: REMOVE INVALID RECORDS
df = df.dropna(subset=[
    "shipment_id",
    "shipment_created_at",
    "planned_eta",
    "actual_eta",
    "delay_hours",
    "distance_km"
])

df = df[
    (df["distance_km"] > 0) &
    (df["warehouse_processing_hours"] >= 0) &
    (df["shipment_created_at"] <= df["planned_eta"]) &
    (df["actual_eta"] >= df["shipment_created_at"])
].copy()

# STEP 6: RECOMPUTE TARGET
df["delay_hours"] = (
    df["actual_eta"] - df["planned_eta"]
).dt.total_seconds() / 3600

# STEP 7: CHECK OUTLIERS (DO NOT DELETE)
print("\n========== OUTLIER REPORT ==========")

for col in [
    "distance_km",
    "warehouse_processing_hours",
    "historical_carrier_delay_avg",
    "delay_hours"
]:
    Q1 = df[col].quantile(0.25)
    Q3 = df[col].quantile(0.75)
    IQR = Q3 - Q1

    outliers = (
        (df[col] < Q1 - 1.5 * IQR) |
        (df[col] > Q3 + 1.5 * IQR)
    ).sum()

    print(f"{col}: {outliers}")

# STEP 8: CHECK CATEGORICAL VALUES
print("\n========== CATEGORICAL VALUES ==========")

for col in text_columns:
    print(f"\n{col}:")
    print(df[col].value_counts(dropna=False))

# STEP 9: CHECK TARGET DISTRIBUTION
print("\n========== TARGET DISTRIBUTION ==========")
print(df["delay_hours"].describe())

print("Early:", (df["delay_hours"] < 0).sum())
print("On-Time:", (df["delay_hours"] == 0).sum())
print("Late:", (df["delay_hours"] > 0).sum())

# STEP 10: SAVE CLEANED DATASET
os.makedirs("dataset/processed", exist_ok=True)

df = df.sort_values("shipment_created_at")

df.to_csv(
    "dataset/processed/shipments_cleaned.csv",
    index=False
)

print("\n========== CLEANING SUMMARY ==========")
print("Final Dataset Shape:", df.shape)
print("Missing Values:\n", df.isnull().sum())
print("\nCleaned dataset saved successfully!")



#6. Prepare the Dataset for ML Training
from sklearn.model_selection import train_test_split



