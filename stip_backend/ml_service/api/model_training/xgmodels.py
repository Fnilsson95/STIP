# Code inspired by: https://www.geeksforgeeks.org/machine-learning/implementation-of-xgboost-extreme-gradient-boosting/, 
# https://datascientyst.com/how-to-open-and-convert-an-sqlite-database-to-a-pandas-dataframe/ 

"""
This file contains the logic for implementing two models.
First is an XGBoost regression model and the other is an XGBoost logistic model.
The file converts database data into a dataframe, then it performs training, testing and validation 
for both models to ensure a high accuracy.
"""

from sklearn.metrics import accuracy_score, mean_squared_error, mean_absolute_error, confusion_matrix, classification_report
import xgboost as xgb
from sklearn.model_selection import train_test_split
import numpy as np
import matplotlib.pyplot as plt
import pandas as pd
from pathlib import Path
import joblib
from sqlalchemy import create_engine
from decouple import config

# 20% of the total data is split for testing and 20% is used for validation 
TEST_SPLIT = 0.2
VALIDATION_SPLIT = 0.25
RANDOM_SEED = 42
TARGET_COLUMN = 'ground_truth'

# Special value to indicate "use all rows"
USE_ALL_ROWS = -1

CURRENT_DIR = Path(__file__).resolve().parent

def get_max_rows_from_env():
    """
    Returns max rows based on environment variable:
    - If MAX_TRAINING_ROWS not set: return 1_000_000 (default)
    - If MAX_TRAINING_ROWS = "unlimited" or "-1": return USE_ALL_ROWS
    - Otherwise: return the integer value
    """
    env_value = config('MAX_TRAINING_ROWS', default='1000000')
    
    if env_value.lower() in ('unlimited', 'all', 'none'):
        return USE_ALL_ROWS
    
    try:
        value = int(env_value)
        if value == -1:
            return USE_ALL_ROWS
        return value
    except ValueError:
        return 1_000_000

# Load data from PostgreSQL
def load_data_into_dataframe(max_rows=None):
    """
    Load bus_data with efficient database-level sampling.
    
    Args:
        max_rows: 
            - None: use environment variable or default (1M)
            - -1 or USE_ALL_ROWS: use all available rows
            - positive int: use that many rows
    """
    # Determine actual max_rows to use
    if max_rows is None:
        max_rows = get_max_rows_from_env()
    
    use_all = (max_rows == USE_ALL_ROWS)
    
    db_url = f"postgresql://{config('DB_USER')}:{config('DB_PASSWORD')}@{config('DB_HOST')}:{config('DB_PORT')}/{config('ML_DB_NAME')}"
    engine = create_engine(db_url)
    
    # Check total size
    with engine.connect() as conn:
        total_rows = pd.read_sql("SELECT COUNT(*) as count FROM bus_data", conn).iloc[0]['count']
    
    print(f"Total rows in database: {total_rows:,}")
    
    # Load data with efficient sampling at database level
    if use_all or total_rows <= max_rows:
        query = "SELECT * FROM bus_data"
        print(f"Loading all {total_rows:,} rows")
        dataframe = pd.read_sql_query(query, engine)
    else:
        sample_ratio = max_rows / total_rows
        query = f"SELECT * FROM bus_data WHERE random() < {sample_ratio} LIMIT {max_rows}"
        print(f"Sampling {max_rows:,} rows from {total_rows:,} (ratio: {sample_ratio:.3f})")
        dataframe = pd.read_sql_query(query, engine)
    
    # Drop date column if exists
    if 'date' in dataframe.columns:
        dataframe = dataframe.drop(columns=["date"])
    
    # Convert object columns to numeric
    for col in dataframe.select_dtypes(include=["object"]).columns:
        dataframe[col] = dataframe[col].astype("category").cat.codes
    
    print(f"Final dataset: {len(dataframe):,} rows")
    return dataframe

# Takes the training data and removes the ground_truth column from the X dataframe.
# Then the data is split into 20% Testing, 20% Validation, and 60% Training.
def load_and_split_data(df, target_col):
    # the "ground_truth" columns is the y value and is dropped from the X dataframe
    y = df[target_col]
    X = df.drop(columns=[target_col])

    # Splitting the data set 80/20, 20% data for testing only
    X_temp, X_test, y_temp, y_test = train_test_split(X, y, test_size=TEST_SPLIT, random_state=RANDOM_SEED)
    # Splitting the remaining 80%, to 75/25, 75% of 80% is 60% training data and 25% of 80% is 20% validation data
    X_train, X_val, y_train, y_val = train_test_split(X_temp, y_temp, test_size=VALIDATION_SPLIT, random_state=RANDOM_SEED)

    split_info = {
        "total_rows": int(len(df)),
        "train_rows": int(len(y_train)),
        "val_rows": int(len(y_val)),
        "test_rows": int(len(y_test)),
        "train_ratio": len(y_train)/len(df) if len(df) else 0,
        "val_ratio": len(y_val)/len(df) if len(df) else 0,
        "test_ratio": len(y_test)/len(df) if len(df) else 0,
    }

    xgb_train = xgb.DMatrix(X_train, y_train)
    xgb_val = xgb.DMatrix(X_val, y_val)
    xgb_test = xgb.DMatrix(X_test, y_test)
    
    return xgb_train, xgb_test, xgb_val, y_test, y_val, split_info

# This function trains the XGboost model, and performs 50 boosting grounds. 
# After training the model is saved into the model output file.
def train_model(xgb_train, is_logistic: bool, output_path: str):
    if(is_logistic):
        print("DEBUG: Specifying parameters for logistic model")
        # Objective of the logistic model is to perform binary classification (on-time, late)
        params = {
        'objective': 'binary:logistic',
            # tree-depth: controls how complex a tree can be. The larger the value the more complex the tree
            'max_depth': 7,
            # Learning rate: controls how big or small each correction step is towards minimising MSE
            'learning_rate': 0.03,
            # Regularisation parameters
            "subsample": 0.9,
            "colsample_bytree": 0.9,
            "lambda": 1,
            "min_child_weight": 1,
            "tree_method": "hist"
        }
        number_of_boosting_rounds = 100
    else:    
        # Objective of the regression model is to predict a continuous value for the bus delay and minimise the MSE cost function
        print("DEBUG: Specifying parameters for regression model")
        params = {
            'objective': 'reg:squarederror',
            # tree-depth: controls how complex a tree can be. The larger the value the more complex the tree
            'max_depth': 9,
            # Learning rate: controls how big or small each correction step is towards minimising MSE
            'learning_rate': 0.02,
            # Regularisation parameters
            "subsample": 0.9,
            "colsample_bytree": 0.9,
            "lambda": 1,
            "min_child_weight": 1,
            "tree_method": "hist"
        }
        number_of_boosting_rounds = 100

    print("DEBUG: Training models")
    model = xgb.train(params=params, dtrain=xgb_train, num_boost_round= number_of_boosting_rounds)

    print("DEBUG: Create joblib files")
    joblib.dump(model, output_path)
    print(f"Model successfully saved to '{output_path}'")
    return model

# This function evaluates how accurate the models predictions are to the actual ground_truth values
def predict_model(model, xgb_test, y_test, is_logistic : bool):
    preds = model.predict(xgb_test)

    if(is_logistic):
        preds = np.round(preds)
        accuracy= accuracy_score(y_test,preds)
        print("---LOGISTIC MODEL---")
        print('Accuracy of the model is:\n', accuracy*100)

        # Produces a confusion matrix for the logistic model
        matrix = confusion_matrix(y_test, preds)
        print("CONFUSION MATRIX: ")
        print(f"{matrix}\n")

        # Produces a classification report for the logistic model
        print("Classification Report: ")
        report = classification_report(y_test, preds, output_dict=True)
        print(classification_report(y_test, preds))

        # Return some metrics to visualize in Django
        return {
            "accuracy": float(accuracy),
            "confusion_matrix": matrix.tolist(),
            "classification_report": report,
        }

    else:
        mse = mean_squared_error(y_test, preds)
        mae = mean_absolute_error(y_test, preds)
        print("---REGRESSION MODEL---")
        print(f"Mean Squared error: {mse}")
        print(f"Mean Absolute error: {mae}\n")
        # If the predicted delay value is within a minute of the actual delay then this is acceptable
        tolerance = 60
        # Creating a precision metric for how accurate the model is when predict a contiuous delay value
        prediction_accuracy = np.mean(np.abs(y_test - preds) <= tolerance)
        prediction_accuracy = prediction_accuracy * 100
        print(f"Model accuracy with a tolerance of {tolerance} seconds")
        print(f"REGRESSION MODEL ACCURACY: {prediction_accuracy:.2f}%\n")

        # Return some metrics to visualize in Django
        return {
            "mse": float(mse),
            "mae": float(mae),
            "tolerance_seconds": tolerance,
            "tolerance_accuracy": float(prediction_accuracy),
        }

def convert_ground_truth(dataframe):
    # Threshold to determine when a bus is "late" vs "on-time"
    logistic_threshold = 0
    # Threshold to determine how early a bus has to be in order to count as a outlier (earlier than 2 minutes)
    early_outlier_threshold = -120

    # Removing all the outlier buses that come earlier than 2 minutes from the dataframe
    dataframe = dataframe[dataframe["ground_truth"] >= early_outlier_threshold]
    # Coverting all the delays values into binary (0,1) based on the threshold value of 0 seconds
    dataframe.loc[:, "ground_truth"] = (dataframe["ground_truth"] > logistic_threshold).astype(int)
    
    return dataframe

# This function runs ALL the above funtions in order to split the data, train the model, and test the accuracy of its prediction
def train_xgb_models(out_dir: Path, max_rows=None) -> dict:
    
    out_dir.mkdir(parents=True, exist_ok=True)
    print("DEBUG: Base output directory created")

    # Create a models folder to store the model joblib files
    models_dir = out_dir / "models"
    models_dir.mkdir(parents=True, exist_ok=True)
    print("DEBUG: Models directory created")

    df = load_data_into_dataframe(max_rows=max_rows)  # Pass max_rows here!
    xgb_train, xgb_test, xgb_val, y_test, y_val, reg_splits = load_and_split_data(df, TARGET_COLUMN)
    print("DEBUG: Done loading data from PostgreSQL")

    # Train, Validate, and Test the Regression model
    is_logistic = False
    regression_path = models_dir / "xgboost_regression_model.joblib"
    print("DEBUG: Enter training regression model")
    regression_model = train_model(xgb_train, is_logistic, output_path=str(regression_path))
    print("Test Accuracy:")
    regression_metrics = predict_model(regression_model, xgb_test, y_test, is_logistic)

    # Convert the dataset for logistic model
    df = convert_ground_truth(df)
    xgb_train, xgb_test, xgb_val, y_test, y_val, cls_splits = load_and_split_data(df, TARGET_COLUMN)

    # Train, Validate, and Test the Logistic model
    is_logistic = True
    logistic_path = models_dir / "xgboost_logistic_model.joblib"
    logistic_model = train_model(xgb_train, is_logistic, output_path=str(logistic_path))
    print("Test Accuracy:")
    logistic_metrics = predict_model(logistic_model, xgb_test, y_test, is_logistic)

    return {
        "regression_path": str(regression_path),
        "classification_path": str(logistic_path),
        "metrics": {
            "regression": regression_metrics,
            "classification": logistic_metrics,
            "splits": {
                "regression": reg_splits,
                "classification": cls_splits,
            },
        }
    }

# if needed to run in CMD
if __name__ == "__main__":
    result = train_xgb_models(CURRENT_DIR)
    print("Training finished. Artifacts & metrics:")
    print(result)