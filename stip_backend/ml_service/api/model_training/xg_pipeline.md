## Instructions

Below are the follow instructions for running the "xgmodels.py" file

NOTE: Ensure you have run 'Usage with pipeline script' in PIPELINE_USAGE.md before moving on.

1. Make sure you are in the root directory of this project (the team8 folder)
2. Make sure you have have a valid "db.sqlite3" file within the "/data" folder (if not following the data pipeline instruction to get feature selected data)
3. Run the following command within the "team8" directory 

```

python stip_backend/ml_service/api/ml/xgmodels.py

```
Running this command will create two folders names "stip_backend/ml_service/api/ml/xgboost_logistic_model.joblib" and "stip_backend/ml_service/api/ml/xgboost_regression_model.joblib"