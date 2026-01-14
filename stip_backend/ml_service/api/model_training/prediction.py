import joblib
import numpy as np
import xgboost as xgb
import pandas as pd 

logistic_model = None
regression_model = None

# This method loads the joblib files for both regression and logistic models 
def load_models(regression_path: str, logistic_path: str):
    global logistic_model, regression_model
    if logistic_model is None:
        logistic_model = joblib.load(logistic_path)
    if regression_model is None:
        regression_model = joblib.load(regression_path)

# Method predicts the bus delay given a single-row of feature data
def predict_bus_delay(row: dict):
    # Make a shallow copy so we don't mutate the original input
    clean = dict(row)

    # 1) Drop non-numeric / unused fields
    clean.pop("date", None)  # we don't feed raw date into XGBoost

    # 2) Ensure route_id is numeric
    if "route_id" in clean:
        try:
            clean["route_id"] = int(clean["route_id"])
        except (TypeError, ValueError):
            clean["route_id"] = 0

    # 3) Ensure core integer features are ints
    for col in ["route_type", "route_direction", "hour", "day_of_week", "stop_sequence", "season"]:
        if col in clean and clean[col] is not None:
            try:
                clean[col] = int(clean[col])
            except (TypeError, ValueError):
                clean[col] = 0

    # 4) Ensure line_name is numeric
    # Training clearly expected a numeric line_name feature.
    if "line_name" in clean:
        val = clean["line_name"]
        if val is None or val == "":
            clean["line_name"] = 0
        else:
            try:
                clean["line_name"] = int(val)
            except (TypeError, ValueError):
                # Fallback if something weird sneaks in
                clean["line_name"] = 0
    else:
        clean["line_name"] = 0

    # 5) hist_avg_delay as float (can be NaN)
    if "hist_avg_delay" in clean:
        val = clean["hist_avg_delay"]
        clean["hist_avg_delay"] = float(val) if val is not None else np.nan
    else:
        clean["hist_avg_delay"] = np.nan

    # 6) Build DataFrame with numeric dtypes only
    df = pd.DataFrame([clean])
    xgb_input = xgb.DMatrix(df)
    
    # Save the logistic value output as a confidence score variable
    confidence_score = logistic_model.predict(xgb_input)[0]
    # Save the value predicted from the logistic model and regression model
    logistic_prediction = int(np.round(confidence_score))
    regression_delay = float(regression_model.predict(xgb_input)[0])
    confidence_score = f"{confidence_score * 100}%"

    # Out-put the final JSON result to send to the frontend
    return {
        "is_late": logistic_prediction,
        "confidence_score": confidence_score,
        "predicted_delay_seconds": regression_delay,
    }

# Predict for multiple rows of data for each "route_id"
def predict_multiple(rows: list):
    results = {}
    for row in rows:
        route_id = str(row["route_id"])
        results[route_id] = predict_bus_delay(row)
    return results
