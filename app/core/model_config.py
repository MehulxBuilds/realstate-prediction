import joblib
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent.parent
MODEL_DIR = BASE_DIR / "model"

model = joblib.load(MODEL_DIR / "house_model.joblib")
features = joblib.load(MODEL_DIR / "house_features.joblib")