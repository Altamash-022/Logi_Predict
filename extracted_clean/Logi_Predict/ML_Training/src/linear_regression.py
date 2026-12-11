
import pandas as pd
import numpy as np
from pathlib import Path

from sklearn.compose import ColumnTransformer
from sklearn.preprocessing import OneHotEncoder
from sklearn.impute import SimpleImputer
from sklearn.pipeline import Pipeline
from sklearn.dummy import DummyRegressor
from sklearn.linear_model import LinearRegression

from sklearn.metrics import (
    mean_absolute_error,
    mean_squared_error,
    r2_score
)

from features import (
    prepare_features,
    CATEGORICAL_FEATURES,
    NUMERIC_FEATURES
)

# STEP 1: Load dataset
BASE_DIR = Path(__file__).resolve().parent.parent

df = pd.read_csv(
    BASE_DIR / "dataset/raw/shipments_india_synthetic_5000.csv"
)

# STEP 2: Convert dates
for col in ["shipment_created_at", "planned_eta", "actual_eta"]:
    df[col] = pd.to_datetime(df[col], errors="coerce")

df = df.dropna(subset=[
    "shipment_created_at",
    "planned_eta",
    "actual_eta",
    "delay_hours"
])

# STEP 3: Sort chronologically
df = df.sort_values(
    "shipment_created_at"
).reset_index(drop=True)

# STEP 4: Split dataset
split_index = int(len(df) * 0.8)

train = df.iloc[:split_index].copy()
test = df.iloc[split_index:].copy()

# Prevent future outcome leakage
cutoff = test["shipment_created_at"].min()
train = train[train["actual_eta"] < cutoff]

X_train = prepare_features(train)
X_test = prepare_features(test)

y_train = train["delay_hours"]
y_test = test["delay_hours"]

# STEP 5: Data preprocessing
numeric_pipeline = Pipeline([
    ("imputer", SimpleImputer(strategy="median"))
])

categorical_pipeline = Pipeline([
    ("imputer", SimpleImputer(strategy="most_frequent")),
    ("encoder", OneHotEncoder(handle_unknown="ignore"))
])

preprocessor = ColumnTransformer([
    ("numeric", numeric_pipeline, NUMERIC_FEATURES),
    ("categorical", categorical_pipeline, CATEGORICAL_FEATURES)
])

# STEP 6: Baseline model
baseline = DummyRegressor(strategy="mean")

baseline.fit(X_train, y_train)

baseline_predictions = baseline.predict(X_test)

# STEP 7: Linear Regression model
model = Pipeline([
    ("preprocessor", preprocessor),
    ("regressor", LinearRegression())
])

# Train model
model.fit(X_train, y_train)

# Generate predictions
predictions = model.predict(X_test)

# STEP 8: Evaluation function
def evaluate(name, actual, predicted):

    mae = mean_absolute_error(actual, predicted)
    rmse = np.sqrt(mean_squared_error(actual, predicted))
    r2 = r2_score(actual, predicted)

    print(f"\n--- {name} ---")
    print(f"MAE: {mae:.4f}")
    print(f"RMSE: {rmse:.4f}")
    print(f"R2 Score: {r2:.4f}")

# STEP 9: Display results
print("\n===== MODEL TRAINING =====")

print("Training records:", len(X_train))
print("Testing records:", len(X_test))

evaluate(
    "BASELINE MODEL",
    y_test,
    baseline_predictions
)

evaluate(
    "LINEAR REGRESSION",
    y_test,
    predictions
)

# STEP 10: Actual vs predicted
results = pd.DataFrame({
    "Actual Delay": y_test.values,
    "Predicted Delay": predictions
})

print("\n--- SAMPLE PREDICTIONS ---")
print(results.head(10))

print("\nModel training completed successfully!")
