
import pandas as pd
import numpy as np
import joblib
import matplotlib.pyplot as plt

from pathlib import Path

from sklearn.metrics import (
    mean_absolute_error,
    mean_squared_error,
    r2_score
)

from sklearn.inspection import permutation_importance

from features import prepare_features

# STEP 1: Project paths
BASE_DIR = Path(__file__).resolve().parent.parent

MODEL_DIR = BASE_DIR / "models"
MODEL_DIR.mkdir(exist_ok=True)

# STEP 2: Load best tuned model
model = joblib.load(
    MODEL_DIR / "best_tuned_model.joblib"
)

# STEP 3: Load dataset
df = pd.read_csv(
    BASE_DIR / "dataset/raw/shipments_india_synthetic_5000.csv"
)

# STEP 4: Convert datetime columns
for col in [
    "shipment_created_at",
    "planned_eta",
    "actual_eta"
]:
    df[col] = pd.to_datetime(
        df[col], errors="coerce"
    )

df = df.dropna(subset=[
    "shipment_created_at",
    "planned_eta",
    "actual_eta",
    "delay_hours"
])

df = df.sort_values(
    "shipment_created_at"
).reset_index(drop=True)

# STEP 5: Final testing dataset
split_index = int(len(df) * 0.8)

test = df.iloc[split_index:].copy()

X_test = prepare_features(test)
y_test = test["delay_hours"]

# STEP 6: Generate predictions
predictions = model.predict(X_test)

# STEP 7: Evaluation metrics
mae = mean_absolute_error(y_test, predictions)

rmse = np.sqrt(
    mean_squared_error(y_test, predictions)
)

r2 = r2_score(y_test, predictions)

model_name = type(
    model.named_steps["regressor"]
).__name__

report = f"""
===== FINAL MODEL EVALUATION =====

Model: {model_name}
Testing Records: {len(X_test)}

MAE: {mae:.4f} hours
RMSE: {rmse:.4f} hours
R2 Score: {r2:.4f}
"""

print(report)

# STEP 8: Save prediction results
results = pd.DataFrame({
    "shipment_id": test["shipment_id"].values,
    "actual_delay_hours": y_test.values,
    "predicted_delay_hours": predictions,
    "error_hours": y_test.values - predictions
})

results.to_csv(
    MODEL_DIR / "test_predictions.csv",
    index=False
)

# STEP 9: Actual vs Predicted graph
plt.figure(figsize=(8, 6))

plt.scatter(
    y_test,
    predictions,
    alpha=0.5
)

minimum = min(y_test.min(), predictions.min())
maximum = max(y_test.max(), predictions.max())

plt.plot(
    [minimum, maximum],
    [minimum, maximum],
    linestyle="--",
    label="Perfect Prediction"
)

plt.xlabel("Actual Delay (Hours)")
plt.ylabel("Predicted Delay (Hours)")
plt.title("Actual vs Predicted Delivery Delay")
plt.legend()
plt.tight_layout()

plt.savefig(
    MODEL_DIR / "actual_vs_predicted.png",
    dpi=300
)

plt.close()

# STEP 10: Residual Error graph
residuals = y_test.values - predictions

plt.figure(figsize=(8, 6))

plt.scatter(
    predictions,
    residuals,
    alpha=0.5
)

plt.axhline(0, linestyle="--")

plt.xlabel("Predicted Delay (Hours)")
plt.ylabel("Residual Error (Hours)")
plt.title("Residual Error Analysis")
plt.tight_layout()

plt.savefig(
    MODEL_DIR / "residual_analysis.png",
    dpi=300
)

plt.close()

# STEP 11: Feature Importance
importance = permutation_importance(
    model,
    X_test,
    y_test,
    scoring="neg_mean_absolute_error",
    n_repeats=10,
    random_state=42,
    n_jobs=-1
)

feature_importance = pd.DataFrame({
    "Feature": X_test.columns,
    "Importance": importance.importances_mean
})

feature_importance = feature_importance.sort_values(
    "Importance",
    ascending=False
)

print("\n--- FEATURE IMPORTANCE ---")
print(feature_importance.to_string(index=False))

feature_importance.to_csv(
    MODEL_DIR / "feature_importance.csv",
    index=False
)

plt.figure(figsize=(10, 6))

plt.barh(
    feature_importance["Feature"],
    feature_importance["Importance"]
)

plt.gca().invert_yaxis()

plt.xlabel("Increase in MAE (Hours)")
plt.title("Shipment Delay Feature Importance")
plt.tight_layout()

plt.savefig(
    MODEL_DIR / "feature_importance.png",
    dpi=300
)

plt.close()

# STEP 12: Save final delivery delay model
joblib.dump(
    model,
    MODEL_DIR / "delivery_delay_model.joblib"
)

# STEP 13: Save evaluation report
with open(
    MODEL_DIR / "evaluation_report.txt",
    "w",
    encoding="utf-8"
) as file:

    file.write(report)

print("\n--- SAMPLE PREDICTIONS ---")
print(results.head(10))

print("\nFinal model evaluation completed!")
print("Final model saved successfully!")
print("All reports and graphs generated!")
