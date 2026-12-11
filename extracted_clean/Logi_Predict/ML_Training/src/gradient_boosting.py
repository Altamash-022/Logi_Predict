
import pandas as pd
import numpy as np
import joblib
from pathlib import Path

from sklearn.compose import ColumnTransformer
from sklearn.preprocessing import OneHotEncoder
from sklearn.impute import SimpleImputer
from sklearn.pipeline import Pipeline
from sklearn.ensemble import GradientBoostingRegressor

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

# STEP 1: Project paths
BASE_DIR = Path(__file__).resolve().parent.parent

MODEL_DIR = BASE_DIR / "models"
MODEL_DIR.mkdir(exist_ok=True)

# STEP 2: Load dataset
df = pd.read_csv(
    BASE_DIR / "dataset/raw/shipments_india_synthetic_5000.csv"
)

# STEP 3: Convert datetime columns
for col in ["shipment_created_at", "planned_eta", "actual_eta"]:
    df[col] = pd.to_datetime(df[col], errors="coerce")

df = df.dropna(subset=[
    "shipment_created_at",
    "planned_eta",
    "actual_eta",
    "delay_hours"
])

# STEP 4: Chronological sorting
df = df.sort_values(
    "shipment_created_at"
).reset_index(drop=True)

# STEP 5: Train-test split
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

# STEP 6: Data preprocessing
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

# STEP 7: Gradient Boosting model
model = Pipeline([
    ("preprocessor", preprocessor),

    ("regressor", GradientBoostingRegressor(
        n_estimators=200,
        learning_rate=0.05,
        max_depth=3,
        random_state=42
    ))
])

# STEP 8: Train model
print("\nTraining Gradient Boosting model...")

model.fit(X_train, y_train)

# STEP 9: Generate predictions
predictions = model.predict(X_test)

# STEP 10: Model evaluation
mae = mean_absolute_error(y_test, predictions)

rmse = np.sqrt(
    mean_squared_error(y_test, predictions)
)

r2 = r2_score(y_test, predictions)

print("\n===== GRADIENT BOOSTING RESULTS =====")

print("Training records:", len(X_train))
print("Testing records:", len(X_test))

print(f"MAE: {mae:.4f}")
print(f"RMSE: {rmse:.4f}")
print(f"R2 Score: {r2:.4f}")

# STEP 11: Save predictions
results = pd.DataFrame({
    "shipment_id": test["shipment_id"].values,
    "actual_delay_hours": y_test.values,
    "predicted_delay_hours": predictions
})

results.to_csv(
    MODEL_DIR / "gradient_boosting_predictions.csv",
    index=False
)

# STEP 12: Save trained model
joblib.dump(
    model,
    MODEL_DIR / "gradient_boosting_model.joblib"
)

print("\n--- SAMPLE PREDICTIONS ---")
print(results.head(10))

print("\nGradient Boosting training completed!")
print("Model saved successfully!")
