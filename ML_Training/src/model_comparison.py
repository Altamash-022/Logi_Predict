
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt

from pathlib import Path

from sklearn.compose import ColumnTransformer
from sklearn.preprocessing import OneHotEncoder
from sklearn.impute import SimpleImputer
from sklearn.pipeline import Pipeline

from sklearn.dummy import DummyRegressor
from sklearn.linear_model import LinearRegression
from sklearn.ensemble import (
    RandomForestRegressor,
    GradientBoostingRegressor
)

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
for col in [
    "shipment_created_at",
    "planned_eta",
    "actual_eta"
]:
    df[col] = pd.to_datetime(df[col], errors="coerce")

df = df.dropna(subset=[
    "shipment_created_at",
    "planned_eta",
    "actual_eta",
    "delay_hours"
])

df = df.sort_values(
    "shipment_created_at"
).reset_index(drop=True)

# STEP 4: Chronological split
train_end = int(len(df) * 0.64)
validation_end = int(len(df) * 0.80)

train = df.iloc[:train_end].copy()
validation = df.iloc[train_end:validation_end].copy()
test = df.iloc[validation_end:].copy()

# Prevent future outcome leakage
train = train[
    train["actual_eta"] <
    validation["shipment_created_at"].min()
]

validation = validation[
    validation["actual_eta"] <
    test["shipment_created_at"].min()
]

X_train = prepare_features(train)
y_train = train["delay_hours"]

X_val = prepare_features(validation)
y_val = validation["delay_hours"]

# STEP 5: Preprocessing function
def build_preprocessor():

    numeric_pipeline = Pipeline([
        ("imputer", SimpleImputer(strategy="median"))
    ])

    categorical_pipeline = Pipeline([
        ("imputer", SimpleImputer(
            strategy="most_frequent"
        )),
        ("encoder", OneHotEncoder(
            handle_unknown="ignore"
        ))
    ])

    return ColumnTransformer([
        ("numeric", numeric_pipeline, NUMERIC_FEATURES),
        ("categorical", categorical_pipeline,
         CATEGORICAL_FEATURES)
    ])

# STEP 6: Define models
models = {

    "Baseline": DummyRegressor(
        strategy="mean"
    ),

    "Linear Regression": LinearRegression(),

    "Random Forest": RandomForestRegressor(
        n_estimators=200,
        max_depth=12,
        random_state=42,
        n_jobs=-1
    ),

    "Gradient Boosting": GradientBoostingRegressor(
        n_estimators=200,
        learning_rate=0.05,
        max_depth=3,
        random_state=42
    )
}

# STEP 7: Train and evaluate models
results = []

for name, regressor in models.items():

    print(f"\nTraining {name}...")

    model = Pipeline([
        ("preprocessor", build_preprocessor()),
        ("regressor", regressor)
    ])

    model.fit(X_train, y_train)

    predictions = model.predict(X_val)

    mae = mean_absolute_error(y_val, predictions)

    rmse = np.sqrt(
        mean_squared_error(y_val, predictions)
    )

    r2 = r2_score(y_val, predictions)

    results.append({
        "Model": name,
        "MAE": mae,
        "RMSE": rmse,
        "R2": r2
    })

# STEP 8: Create comparison table
comparison = pd.DataFrame(results)

comparison = comparison.sort_values(
    "MAE"
).reset_index(drop=True)

print("\n===== MODEL COMPARISON =====")

print("Training records:", len(train))
print("Validation records:", len(validation))
print("Reserved test records:", len(test))

print(comparison.round(4).to_string(index=False))

# STEP 9: Identify best model
best_model = comparison.iloc[0]

print("\n===== BEST VALIDATION MODEL =====")

print("Model:", best_model["Model"])
print("MAE:", round(best_model["MAE"], 4))
print("RMSE:", round(best_model["RMSE"], 4))
print("R2:", round(best_model["R2"], 4))

# STEP 10: Save comparison results
comparison.to_csv(
    MODEL_DIR / "model_comparison.csv",
    index=False
)

# STEP 11: Generate comparison graphs
for metric in ["MAE", "RMSE", "R2"]:

    plt.figure(figsize=(10, 5))

    plt.bar(
        comparison["Model"],
        comparison[metric]
    )

    plt.title(f"Model Comparison - {metric}")
    plt.xlabel("Machine Learning Models")
    plt.ylabel(metric)
    plt.xticks(rotation=15)
    plt.tight_layout()

    plt.savefig(
        MODEL_DIR / f"{metric.lower()}_comparison.png",
        dpi=300
    )

    plt.close()

print("\nModel comparison completed successfully!")
print("Results and graphs saved in models folder.")
