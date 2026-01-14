just run the following command after following PIPELINE_USAGE.md:
```
python stip_backend/model_training/ml.py
```

Running the script will create a "base_logistic_regression_model.joblib" in the ml directory. That can be used to load, and retrain the model.

The ml.py file also generates a classification report in the ml directory, which gets replaced on every run. So be careful to save the report.
