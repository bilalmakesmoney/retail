from pathlib import Path
# pyrefly: ignore [missing-import]
import joblib

MODEL_DIR = Path("app/ml/models")
MODEL_DIR.mkdir(parents=True, exist_ok=True)


class ModelManager:

    @staticmethod
    def model_path(product_name: str):
        safe_name = (
            product_name
            .replace(" ", "_")
            .replace("/", "_")
        )

        return MODEL_DIR / f"{safe_name}.pkl"

    @staticmethod
    def save(product_name, model):

        path = ModelManager.model_path(product_name)

        joblib.dump(model, path)

    @staticmethod
    def load(product_name):

        path = ModelManager.model_path(product_name)

        if path.exists():
            return joblib.load(path)

        return None