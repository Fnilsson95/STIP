# Local ML Model Training Guide

This guide explains how to run **ML model training locally** and upload trained models to the Kubernetes cluster. The structure mirrors the **Data Pipeline Guide** for consistency.

---

## What the Training Does

The local training workflow:

1. Connects to the Kubernetes PostgreSQL database via port-forwarding
2. Loads processed historical data (`bus_data`)
3. Trains ML models locally (no row limits unless specified)
4. Versions and registers the model in the database
5. Uploads model artifacts to the `ml-service` persistent volume
6. Makes the model selectable in the frontend

---

## Why Train Locally?

* **No memory constraints** – not limited to the 1M row cap used in-cluster
* **Faster iteration** – use your local CPU/RAM
* **Better models** – train on the full historical dataset
* **Same deployment path** – artifacts and metadata end up exactly where production expects them

---

## Prerequisites

### 1. Port-forward to Kubernetes PostgreSQL

Keep this running in a separate terminal:

```bash
kubectl port-forward deployment/postgres 5433:5432
```

---

### 2. Create run_training.sh

Create a helper script so you don’t need to export environment variables manually every time.

Create `run_training.sh` inside `ml_service/`:

```bash
#!/bin/bash

export DB_HOST=localhost
export DB_PORT=5433
export DB_USER=stipadmin
export DB_PASSWORD=<PASSWORD_HERE>
export ML_DB_NAME=stip_ml

python train_and_upload.py "$@"
```

Make it executable:

```bash
chmod +x run_training.sh
```

This mirrors how `run_pipeline.sh` is used for the data pipeline and ensures a consistent workflow.

---

## Running the Training

Run everything from the `ml_service/` directory:

```bash
cd stip_backend/ml_service
./run_training.sh --model-name <MODEL_NAME> --max-rows unlimited
```

---

## Parameters

* `--model-name` (**required**)

  * Logical name for the model (shown in frontend)

* `--max-rows`

  * `unlimited` – use all available data (recommended)
  * `default` – 1M rows (same as Kubernetes training)
  * `<number>` – custom row limit (e.g. `5000000`)

* `--model-version`

  * Model version number
  * Default: `1.0`

* `--skip-training`

  * Skips training and only uploads existing artifacts
  * Useful for redeployments or debugging

---

## Examples

````bash
# Train with full dataset (recommended)
./run_training.sh --model-name production_v1 --max-rows unlimited

# Train with a custom row limit
./run_training.sh --model-name test_5m --max-rows 5000000

# Re-upload existing artifacts without retraining
./run_training.sh --model-name production_v1 --skip-training
```bash
# Train with full dataset (recommended)
python train_and_upload.py --model-name production_v1 --max-rows unlimited

# Train with a custom row limit
python train_and_upload.py --model-name test_5m --max-rows 5000000

# Re-upload existing artifacts without retraining
python train_and_upload.py --model-name production_v1 --skip-training
````

---

## Training Stages

The script performs the following steps:

1. **Data loading** – queries `bus_data` from PostgreSQL
2. **Feature preparation** – applies the same feature logic as production
3. **Model training** – trains XGBoost-based models locally
4. **Artifact generation** – saves trained models and metadata
5. **Database registration** – inserts model + version records
6. **Artifact upload** – copies files to the ml-service volume

---

## After Training

### 1. Restart ml-service

```bash
kubectl rollout restart deployment ml-service
```

This forces the service to reload available models.

---

### 2. Verify in Frontend

* Open: [http://34.88.58.9](http://34.88.58.9)
* Navigate to **Models**
* Confirm your model appears
* Set it as the **active model** for predictions

---

## Verification

### Check database registration

```bash
kubectl exec -it deployment/postgres -- psql -U stipadmin -d stip_ml -c \
  "SELECT name, created_at FROM api_mlmodel ORDER BY created_at DESC LIMIT 5;"
```

---

### Check uploaded files

```bash
kubectl exec -it deployment/ml-service -- \
  ls -lah /app/ml_artifacts/<MODEL_NAME>/v10/models/
```

You should see trained model files and metadata.

---

## Troubleshooting

### "Connection refused" to database

* Ensure port-forward is running:

  ```bash
  kubectl port-forward deployment/postgres 5433:5432
  ```
* Verify all environment variables are set correctly

---

### "Model directory not found"

* Run the script from `ml_service/`
* Ensure training completed successfully
* Verify `ml_artifacts/<MODEL_NAME>/v10/` exists locally before upload

---

### Model does not appear in frontend

* Restart ml-service:

  ```bash
  kubectl rollout restart deployment ml-service
  ```
* Confirm both model **and version** exist in the database
* Check artifact path inside the container

---

## Files Involved

Training-related files:

* `train_and_upload.py` – Main entrypoint (local training + upload)
* `api/management/commands/train_local.py` – Django management command
* `api/model_training/xgmodels.py` – Model definitions
* `api/model_training/training_wrapper.py` – Training orchestration logic

---

## Relationship to Data Pipeline

* **Pipeline** populates `bus_data`
* **Training** consumes `bus_data`
* You can rerun training at any time without rerunning the pipeline
* Better / more data → retrain → redeploy model

This separation allows fast iteration without reprocessing historical data.
