import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
import os

# Load original dataset
df = pd.read_csv(
    "dataset/raw/shipments_india_synthetic_5000.csv"
)

# Create graphs folder
os.makedirs("reports/graphs", exist_ok=True)

# Calculate IQR
Q1 = df["delay_hours"].quantile(0.25)
Q3 = df["delay_hours"].quantile(0.75)

IQR = Q3 - Q1

lower_bound = Q1 - 1.5 * IQR
upper_bound = Q3 + 1.5 * IQR

# Detect outliers
outliers = df[
    (df["delay_hours"] < lower_bound) |
    (df["delay_hours"] > upper_bound)
]

print("\n--- OUTLIER ANALYSIS ---")
print("Q1:", Q1)
print("Q3:", Q3)
print("IQR:", IQR)
print("Lower boundary:", lower_bound)
print("Upper boundary:", upper_bound)
print("Total outliers:", len(outliers))

print("Outlier percentage:",
      round(len(outliers) / len(df) * 100, 2))

# Graph 1: Histogram with KDE
plt.figure(figsize=(10, 6))

sns.histplot(
    df["delay_hours"],
    bins=30,
    kde=True
)

plt.title("Delivery Delay Distribution")
plt.xlabel("Delay Hours")
plt.ylabel("Frequency")
plt.tight_layout()

plt.savefig(
    "reports/graphs/delay_distribution.png",
    dpi=300
)

plt.show()
plt.close()

# Graph 2: Box plot
plt.figure(figsize=(10, 5))

sns.boxplot(x=df["delay_hours"])

plt.title("Delivery Delay Outlier Analysis")
plt.xlabel("Delay Hours")
plt.tight_layout()

plt.savefig(
    "reports/graphs/delay_boxplot.png",
    dpi=300
)

plt.show()
plt.close()

# Save outlier records for investigation
outliers.to_csv(
    "reports/outlier_records.csv",
    index=False
)

print("\nGraphs and outlier report saved successfully!")