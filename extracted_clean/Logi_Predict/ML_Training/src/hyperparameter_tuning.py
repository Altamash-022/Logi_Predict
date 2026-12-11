
import pandas as pd
import numpy as np
import joblib

from pathlib import Path

from sklearn.compose import ColumnTransformer
from sklearn.preprocessing import OneHotEncoder
from sklearn.impute import SimpleImputer
from sklearn.pipeline import Pipeline

from sklearn.ensemble import (
    RandomForestRegressor,
    GradientBoostingRegressor
)

from sklearn.linear_model import LinearRegression
from sklearn.dummy import DummyRegressor

from sklearn.model_selection import (
    GridSearchCV,
    TimeSeriesSplit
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

# STEP 4: Reserve final test dataset
split_index = int(len(df) * 0.8)

train = df.iloc[:split_index].copy()
test = df.iloc[split_index:].copy()

cutoff = test["shipment_created_at"].min()

train = train[
    train["actual_eta"] < cutoff
].reset_index(drop=True)

X_train = prepare_features(train)
y_train = train["delay_hours"]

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

# STEP 6: Chronological cross-validation
tscv = TimeSeriesSplit(n_splits=3)

cv_splits = []

for train_idx, val_idx in tscv.split(X_train):

    val_start = train.iloc[val_idx][
        "shipment_created_at"
    ].min()

    available = (
        train.iloc[train_idx]["actual_eta"] < val_start
    ) & (
        train.iloc[train_idx]["shipment_created_at"] < val_start
    )

    safe_train_idx = train_idx[available.to_numpy()]

    cv_splits.append((safe_train_idx, val_idx))

# STEP 7: Define models and parameter grids
models = {
    "Baseline": (
        DummyRegressor(strategy="mean"),
        {}
    ),

    "Linear Regression": (
        LinearRegression(),
        {}
    ),

    "Random Forest": (
        RandomForestRegressor(
            random_state=42,
            n_jobs=1
        ),
        {
            "regressor__n_estimators": [100, 200],
            "regressor__max_depth": [8, 12, 16],
            "regressor__min_samples_leaf": [1, 3]
        }
    ),

    "Gradient Boosting": (
        GradientBoostingRegressor(
            random_state=42
        ),
        {
            "regressor__n_estimators": [100, 200],
            "regressor__learning_rate": [0.05, 0.1],
            "regressor__max_depth": [2, 3, 4]
        }
    )
}

# STEP 8: Hyperparameter tuning
results = []

best_model = None
best_mae = float("inf")
best_name = None

for name, (regressor, params) in models.items():

    print(f"\nTuning {name}...")

    pipeline = Pipeline([
        ("preprocessor", build_preprocessor()),
        ("regressor", regressor)
    ])

    grid_search = GridSearchCV(
        estimator=pipeline,
        param_grid=params,
        scoring="neg_mean_absolute_error",
        cv=cv_splits,
        n_jobs=-1,
        verbose=1,
        refit=True
    )

    grid_search.fit(X_train, y_train)

    mae = -grid_search.best_score_

    print("Best Parameters:", grid_search.best_params_)
    print("Cross-validation MAE:", round(mae, 4))

    results.append({
        "Model": name,
        "CV_MAE": mae,
        "Best_Parameters": str(grid_search.best_params_)
    })

    if mae < best_mae:

        best_mae = mae
        best_model = grid_search.best_estimator_
        best_name = name

# STEP 9: Comparison results
comparison = pd.DataFrame(results)

comparison = comparison.sort_values(
    "CV_MAE"
).reset_index(drop=True)

print("\n===== TUNING RESULTS =====")
print(comparison.to_string(index=False))

# STEP 10: Save results
comparison.to_csv(
    MODEL_DIR / "tuning_results.csv",
    index=False
)

# STEP 11: Save best model
joblib.dump(
    best_model,
    MODEL_DIR / "best_tuned_model.joblib"
)

print("\n===== BEST TUNED MODEL =====")

print("Model:", best_name)
print("Cross-validation MAE:", round(best_mae, 4))

print("\nHyperparameter tuning completed!")
print("Best model saved successfully!")
