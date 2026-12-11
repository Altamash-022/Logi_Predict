from pathlib import Path
import pandas as pd

path = Path(__file__).resolve().parent / "dataset/raw/shipments_india_synthetic_5000.csv"
df = pd.read_csv(path)
print(df.head())
print("Dataset shape:", df.shape)
print("Column names:", df.columns.tolist())
