
import pandas as pd

from src.predictor import model, metadata


importance = pd.DataFrame({
    "feature": metadata["features"],
    "importance": model.feature_importances_
})

importance = importance.sort_values(
    "importance",
    ascending=False
)

importance["percentage"] = (
    importance["importance"] * 100
).round(2)

print("=" * 55)
print("CYBERSENTINEL AI - FEATURE IMPORTANCE")
print("=" * 55)

print(importance.to_string(index=False))
