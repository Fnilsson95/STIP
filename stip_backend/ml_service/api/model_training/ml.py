import numpy as np
import pandas as pd
import os
import joblib

from sklearn.linear_model import LogisticRegression
from sklearn.model_selection import train_test_split
from sklearn.metrics import accuracy_score, classification_report

DATA_FILE = "stip_backend/ml_service/api/data/raw/static/sl_gtfs/2024-01-01/feature_selected_bus_data.csv"
VAL_REPORT_OUTPUT_FILE = "stip_backend/ml_service/api/model_training/classification_report.csv"
TEST_REPORT_OUTPUT_FILE = "stip_backend/ml_service/api/model_training/test_classification_report.csv"
MODEL_OUTPUT_FILE = "stip_backend/ml_service/api/model_training/base_logistic_regression_model.joblib"

RANDOM_SEED = 42

TARGET_COLUMN = 'ground_truth'
MAX_ITERATIONS = 10000

# Splits the data 80/20 first
TEST_SPLIT = 0.2
# Splits the data of the 80% to make 60/20/20 split data
VALIDATION_SPLIT = 0.25

def load_and_split_data(data_path: str, target_col: str):
    if not os.path.exists(data_path):
        print(f"Error: Dataset file not found at '{data_path}'.")
        exit()

    data = pd.read_csv(data_path)

    y = data[target_col]
    X = data.drop(columns=[target_col])

    print(f"Dataset loaded with {len(data)} samples and {X.shape[1]} features.")
    print(f"Feature X columns:\n{X.columns.tolist()}")

    X_temp, X_test, y_temp, y_test = train_test_split(X, y, test_size=TEST_SPLIT, random_state=RANDOM_SEED)
    
    X_train, X_val, y_train, y_val = train_test_split(X_temp, y_temp, test_size=VALIDATION_SPLIT, random_state=RANDOM_SEED)
    
    print(f"Training set: {len(X_train):,} samples ({len(X_train)/len(data):.0%})")
    print(f"Validation set: {len(X_val):,} samples ({len(X_val)/len(data):.0%})")
    print(f"Testing set: {len(X_test):,} samples ({len(X_test)/len(data):.0%})")
    
    return X_train, X_val, X_test, y_train, y_val, y_test


def train_model(X_train: pd.DataFrame, y_train: pd.Series, model_path: str) -> LogisticRegression:
    print("\nTraining logistic regression model")
    
    model = LogisticRegression(max_iter=MAX_ITERATIONS, solver='liblinear', random_state=RANDOM_SEED)
    model.fit(X_train, y_train)
    
    print("Training logistic regression complete.")
    
    joblib.dump(model, model_path)
    print(f"Model successfully saved to '{model_path}'")
    return model


def evaluate_and_save_report(model: LogisticRegression, X_set: pd.DataFrame, y_set: pd.Series, report_path: str) -> None:
    y_pred = model.predict(X_set)
    accuracy = accuracy_score(y_set, y_pred)
    
    print("\nModel Evaluation")
    print(f"Model Accuracy: {accuracy:.4f}")

    report_dict = classification_report(y_set, y_pred, output_dict=True)
    report_df = pd.DataFrame(report_dict).transpose()
    
    print(f"\nClassification Report:\n{report_df}")

    report_df.to_csv(report_path)
    print(f"\nClassification report saved to '{report_path}'!")


def pipeline():
    X_train, X_val, X_test, y_train, y_val, y_test = load_and_split_data(DATA_FILE, TARGET_COLUMN)
    model = train_model(X_train, y_train, MODEL_OUTPUT_FILE)
    # Evaluate on the eval set
    evaluate_and_save_report(model, X_val, y_val, VAL_REPORT_OUTPUT_FILE)
    # Evaluate on the test set
    evaluate_and_save_report(model, X_test, y_test, TEST_REPORT_OUTPUT_FILE)



if __name__ == "__main__":
    pipeline()
