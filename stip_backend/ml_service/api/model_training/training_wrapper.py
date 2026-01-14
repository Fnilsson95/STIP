from .xgmodels import train_xgb_models
from pathlib import Path

# This will be the function that will be used in Django, 
# it generally outputs a model name + version and calls the XGBoost training function

def train_models_for_name(model_name: str, version: int, max_rows=None) -> dict:
    """
    Train models for a given name and version.
    
    Args:
        model_name: Name of the model
        version: Version number
        max_rows: Maximum rows to use for training
                  - None: use env var or default (1M)
                  - -1: use all available rows
                  - positive int: use that many rows
    """
    base_dir = Path("ml_artifacts") / model_name / f"v{version}"
    return train_xgb_models(base_dir, max_rows=max_rows)
