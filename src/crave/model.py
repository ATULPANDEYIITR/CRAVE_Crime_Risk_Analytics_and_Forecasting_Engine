from __future__ import annotations

from pathlib import Path

import joblib
import numpy as np
import pandas as pd
from sklearn.ensemble import RandomForestRegressor
from sklearn.metrics import mean_absolute_error, mean_squared_error
from sklearn.utils.validation import check_is_fitted

FEATURE_COLUMNS = [
    "hour",
    "day_of_week",
    "day_of_month",
    "month",
    "year",
    "is_weekend",
    "hour_sin",
    "hour_cos",
    "latitude_grid",
    "longitude_grid",
]


class CrimeRiskModel:
    """Random-forest regression wrapper for caller-supplied aggregate targets.

    The class does not define a target label or claim operational validity. The
    caller is responsible for selecting a meaningful, leakage-free target.
    """

    def __init__(
        self, n_estimators: int = 200, random_state: int = 42
    ) -> None:
        if isinstance(n_estimators, bool) or not isinstance(n_estimators, int):
            raise TypeError("n_estimators must be an integer.")
        if n_estimators < 1:
            raise ValueError("n_estimators must be at least 1.")
        self.model = RandomForestRegressor(
            n_estimators=n_estimators,
            random_state=random_state,
            n_jobs=1,
        )

    @staticmethod
    def _features(frame: pd.DataFrame) -> pd.DataFrame:
        if not isinstance(frame, pd.DataFrame):
            raise TypeError("Model features must be provided as a pandas DataFrame.")
        missing = set(FEATURE_COLUMNS).difference(frame.columns)
        if missing:
            raise ValueError(f"Missing model feature columns: {sorted(missing)}")
        features = frame.loc[:, FEATURE_COLUMNS].apply(
            pd.to_numeric, errors="coerce"
        )
        values = features.to_numpy(dtype=float, na_value=np.nan)
        if values.shape[0] == 0:
            raise ValueError("Model feature data cannot be empty.")
        if not np.isfinite(values).all():
            raise ValueError("Model features must contain only finite numeric values.")
        return features

    @staticmethod
    def _target(target: pd.Series, expected_length: int) -> np.ndarray:
        try:
            values = np.asarray(target, dtype=float)
        except (TypeError, ValueError) as exc:
            raise TypeError("Model target must contain numeric values.") from exc
        if values.ndim != 1:
            raise ValueError("Model target must be one-dimensional.")
        if len(values) != expected_length:
            raise ValueError("Model target length must match the feature row count.")
        if not np.isfinite(values).all():
            raise ValueError("Model target must contain only finite values.")
        return values

    def fit(
        self, frame: pd.DataFrame, target: pd.Series
    ) -> "CrimeRiskModel":
        """Fit the model after checking feature and target shape and values."""
        features = self._features(frame)
        values = self._target(target, len(features))
        self.model.fit(features, values)
        return self

    def predict(self, frame: pd.DataFrame) -> pd.Series:
        """Predict scores; raises a clear error if fit has not been called."""
        check_is_fitted(self.model)
        features = self._features(frame)
        predictions = self.model.predict(features)
        return pd.Series(
            predictions, index=frame.index, name="predicted_risk", dtype=float
        )

    def evaluate(
        self, frame: pd.DataFrame, target: pd.Series
    ) -> dict[str, float]:
        """Return MAE and RMSE for aligned, finite actual and predicted values."""
        actual = self._target(target, len(frame))
        predicted = self.predict(frame).to_numpy(dtype=float)
        return {
            "mae": float(mean_absolute_error(actual, predicted)),
            "rmse": float(mean_squared_error(actual, predicted) ** 0.5),
        }

    def save(self, path: str | Path) -> None:
        """Persist a fitted model; only load files from trusted sources."""
        check_is_fitted(self.model)
        output_path = Path(path).expanduser()
        output_path.parent.mkdir(parents=True, exist_ok=True)
        joblib.dump(self, output_path)

    @staticmethod
    def load(path: str | Path) -> "CrimeRiskModel":
        """Load a trusted local model artifact (joblib files are executable data)."""
        model_path = Path(path).expanduser()
        if not model_path.is_file():
            raise FileNotFoundError(f"Model file not found: {model_path}")
        loaded = joblib.load(model_path)
        if not isinstance(loaded, CrimeRiskModel):
            raise TypeError("The saved object is not a CrimeRiskModel.")
        check_is_fitted(loaded.model)
        return loaded
