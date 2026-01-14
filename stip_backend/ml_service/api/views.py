from rest_framework import viewsets, status
from rest_framework.decorators import action
from rest_framework.response import Response
from django.views.decorators.csrf import csrf_exempt
from django.http import JsonResponse
from .models import MLModel, MLModelVersion
from decimal import Decimal
from .serializers import MLModelSerializer, MLModelVersionSerializer
from .model_training.training_wrapper import train_models_for_name
from .model_training.prediction import load_models, predict_multiple, predict_bus_delay
import json
import shutil
from pathlib import Path
from django.conf import settings
from django.core.management import call_command
import psycopg2
from decouple import config


"""
Helper function for ML Controller:- 

Functions that help implement certain side-logics for the main controller logic
"""


# ML_ARTIFACTS_ROOT: root to app folder then into ml_artifacts
ML_ARTIFACTS_ROOT = Path(settings.BASE_DIR) / "ml_artifacts"

# Required and disallowed columns for prediction input validation
REQUIRED_COLUMNS = [
    "route_id", "route_type", "route_direction", "hour",
    "day_of_week", "stop_sequence", "season", "ground_truth", "line_name"
]
DISALLOWED_COLUMNS = {"date"}

# Quick helper to open Postgres connection for endpoints
def get_pg_conn():
    return psycopg2.connect(
        host=config("DB_HOST"),
        port=config("DB_PORT", cast=int, default=5432),
        user=config("DB_USER"),
        password=config("DB_PASSWORD"),
        dbname=config("ML_DB_NAME"),
        connect_timeout=5,
    )

# Get the current active+ready model. Otherwise, fall back to the current_version
def get_active_version():
    version = MLModelVersion.objects.filter(model__is_active=True, status="ready").first()
    if version:
        return version
    current = MLModelVersion.objects.filter(model__current_version__isnull=False, status="ready").first()
    return current

# Load the ML model joblib files, in order for them to be used to predict delays
def load_models_by_name(model_name: str = "default"):
    print(f"CURRENT MODEL BEING USED: {model_name}")
    try:
        # Get the ml_model object by name
        model_obj = MLModel.objects.get(name=model_name)
        version = model_obj.current_version
        if not version:
            print(f"[MODEL LOADER] No current_version set for model '{model_name}'.")
            return
        # Isolate the paths of the regression joblib file and the logistic joblib file
        regression_path = version.regression_path
        logistic_path = version.classification_path
        regression_path = Path(regression_path)
        logistic_path = Path(logistic_path)
        
        # Error checking in case the model paths are empty
        if not regression_path or not logistic_path:
            print(f"[MODEL LOADER] Model '{model_name}' has missing artifact paths.")
            return
        # Call the load_models function from "prediction.py" to load the regression and logistic model
        load_models(regression_path, logistic_path)
        # DEBUGGING STATEMENT
        print(f"[MODEL LOADER] Successfully loaded models for '{model_name}'.")
    except MLModel.DoesNotExist:
        # DEBUGGING STATEMENT
        print(f"[MODEL LOADER] No MLModel with name '{model_name}' found.")
    except Exception as e:
        # DEBUGGING STATEMENT
        print(f"[MODEL LOADER] Error loading model '{model_name}': {e}")   

    # DEBUGGING STATEMENT
    print("FINISH LOADING MODELS")

# Exempt from "Cross-Site Request Forgery"
@csrf_exempt
# This method calls the predict_bus_delay method from the "prediction.py" file in-order to predict the delay of a bus with one rows worth of data
def predict_trip(request):
    if request.method != "POST":
        return JsonResponse({"error": "POST only"}, status=405)

    try:
        data = json.loads(request.body)
    except json.JSONDecodeError:
        return JsonResponse({"error": "Invalid JSON"}, status=400)

    # Case 1 — Single dictionary (what travel_planner sends right now)
    if isinstance(data, dict):
        route_id = data.get("route_id")
        if route_id is None:
            return JsonResponse({"error": "Missing 'route_id' in payload"}, status=400)

        try:
            # Single-row prediction
            result = predict_bus_delay(data)
        except Exception as e:
            print("[predict_trip] Error in predict_bus_delay(single):", e)
            return JsonResponse({"error": "Prediction failed"}, status=500)

        # Shape matches travel_planner.call_ml_service expectations:
        # { "is_late": ..., "confidence_score": ..., "predicted_delay_seconds": ... }
        print("THIS IS THE CONTINUOUS DELAY", result)
        return JsonResponse(result, status=200)

    # Case 2 — List of dictionaries (batch mode)
    if isinstance(data, list):
        try:
            # {route_id: {is_late, confidence_score, predicted_delay_seconds}, ...}
            result = predict_multiple(data)
        except Exception as e:
            print("[predict_trip] Error in predict_multiple(batch):", e)
            return JsonResponse({"error": "Prediction failed"}, status=500)

        # result is a dict, safe=True is fine (and default anyway)
        return JsonResponse(result, safe=True, status=200)

    # Anything else → error
    return JsonResponse({"error": "Input must be a dict or list of dicts"}, status=400)

# delete_model_artifacts: Delete folder of a specific model in ml_artifacts
def delete_model_artifacts(model_name: str):
    model_dir = ML_ARTIFACTS_ROOT / model_name

    if model_dir.exists() and model_dir.is_dir():
        shutil.rmtree(model_dir) # delete model directory 


# Delete all contents inside ml_artifacts, and create root folder again.
def clear_all_artifacts():
    if ML_ARTIFACTS_ROOT.exists():
        shutil.rmtree(ML_ARTIFACTS_ROOT)
    
    ML_ARTIFACTS_ROOT.mkdir(parents=True, exist_ok=True)

"""
Controller for ML models.

This uses Django's REST Framework where:-

GET /api/models/ → MLModelViewSet.list
POST /api/models/ → MLModelViewSet.create
GET /api/models/{pk}/ → MLModelViewSet.retrieve
PUT /api/models/{pk}/ → MLModelViewSet.update
PATCH /api/models/{pk}/ → MLModelViewSet.partial_update
DELETE /api/models/{pk}/ → MLModelViewSet.destroy

TO-DO:
Add async calls
"""


class MLModelViewSet(viewsets.ModelViewSet):
    queryset = MLModel.objects.all().order_by("id")
    serializer_class = MLModelSerializer

    """
    Create a new model alongside training a new version
    POST /api/models
    """

    # Accept any number of arguments, arbritary keyword arguments
    def create(self, request, *args, **kwargs):

        # set name
        name = request.data.get("name")

        # error handling
        if not name:
            return Response({"detail": "Name is required"}, status=400)
        
        if MLModel.objects.filter(name=name).exists():
            return Response({"detail": "Model with this name already exists"}, status=400)
        
        # create a model
        ml_model = MLModel.objects.create(name=name)

        # creation version model in training
        version_num = Decimal("1.0")
        version_obj = MLModelVersion.objects.create(
            model = ml_model,
            version = version_num,
            regression_path = "",
            classification_path = "",
            status = "training",
        )

        try:
            # train the model
            result = train_models_for_name(ml_model.name, version_num) 

            # fill in the results
            version_obj.regression_path = result["regression_path"]
            version_obj.classification_path = result["classification_path"]
            version_obj.metrics = result["metrics"]
            # passed the training
            version_obj.status = "ready"
            # save to db
            version_obj.save()

            # set current_version to the MLModel
            ml_model.current_version = version_obj
            ml_model.save(update_fields=["current_version"])

        except Exception as e:
            # failed the training
            version_obj.status = "failed"
            version_obj.save()
            return Response(
                {"detail": f"Training failed: {e}"},
                status = status.HTTP_500_INTERNAL_SERVER_ERROR,
            )
        
        # Send back the created model
        serializer = self.get_serializer(ml_model)
        # load_models_by_name(ml_model.name)
        return Response(serializer.data, status=status.HTTP_201_CREATED)


    """
    Creates a new version of this model and trains it.
    POST /api/models/{id}/retrain/
    """
    
    # actions here specify the url's parameters, 
    # in this case detail=True means it will only affect for a single instance of an object
    # detail=False means it will affect the whole collection
    @action(detail=True, methods=["post"])
    def retrain(self, request, pk=None):

        # get the model
        ml_model = self.get_object()

        # newest version is first cuz we order by = ["-version"]
        last_version = ml_model.versions.first()
        if last_version:
            next_version = last_version.version + Decimal("0.1")
        else:
            next_version = Decimal("1.0")

        # create new version model for training
        version_obj = MLModelVersion.objects.create(
            model=ml_model,
            version=next_version,
            regression_path="",
            classification_path="",
            status="training",
        )

        try:
            # train the model
            result = train_models_for_name(ml_model.name, next_version)

            # fill in the results
            version_obj.regression_path = result["regression_path"]
            version_obj.classification_path = result["classification_path"]
            version_obj.metrics = result["metrics"]
            
            # passed the training & save the version
            version_obj.status = "ready"
            version_obj.save()

            # save model to db
            ml_model.current_version = version_obj
            ml_model.save()

            serializer = MLModelVersionSerializer(version_obj)
            return Response(serializer.data, status=status.HTTP_201_CREATED)
        except Exception as e:
            # failed the training
            version_obj.status = "failed"
            version_obj.save()

            # Send back failed training the model
            return Response(
                {"detail": f"Retraining failed: {e}"},
                status=status.HTTP_500_INTERNAL_SERVER_ERROR,
            )

    """
    Get all trained versions of this model
    Route: GET /api/models/{id}/versions/
    """
    @action(detail=True, methods=["get"])
    def versions(self, request, pk=None):

        # get the object
        ml_model = self.get_object()
        # and all its models
        versions = ml_model.versions.all()

        # send back to response
        serializer = MLModelVersionSerializer(versions, many=True)
        return Response(serializer.data)

    """
    Delete a model and all its trained versions as well as removing its respective joblib
    Route: DELETE /api/models/{id}/
    """
    def destroy(self, request, *args, **kwargs):
        # get the model
        ml_model = self.get_object()
        name = ml_model.name

        # delete it alongside its versions
        delete_model_artifacts(name)
        ml_model.delete()
        return Response(
            {"detail": f"Model '{name}' was deleted."},
            status=status.HTTP_200_OK
        )

    """
    Delete all models and their trained versions as well as removing their respective joblib files
    Route: DELETE /api/models/
    """
    # here, we update the url_path to include /api/models/purge, since Django's REST Framework only come with the basic URLs
    @action(detail=False, methods=["delete"], url_path="purge")
    def delete_all(self, request):
        # call the helper function to delete all models
        clear_all_artifacts()
        # since it gives deleted count and the breakdown per model, we dont really care much about the breakdown, so _ is throwaway variable by convention
        deleted_count, _ = MLModel.objects.all().delete()

        return Response(
            {"detail": f"Deleted {deleted_count} models."},
            status = status.HTTP_200_OK
        )
    
    @action(detail=True, methods=["post"], url_path="set-version")
    def set_version(self, request, pk=None):
        ml_model = self.get_object()

        version_id = request.data.get("version_id")
        version_str = request.data.get("version")

        if not version_id and not version_str:
            return Response({"detail": "version_id or version is required"}, status=400)

        versions = ml_model.versions.filter(status="ready")

        version_obj = None
        if version_id:
            version_obj = versions.filter(id=version_id).first()
        else:
            try:
                version_num = Decimal(str(version_str))
            except Exception:
                return Response({"detail": "invalid version"}, status=400)
            version_obj = versions.filter(version=version_num).first()

        if not version_obj:
            return Response({"detail": "version not found or not ready"}, status=404)

        ml_model.current_version = version_obj
        ml_model.save(update_fields=["current_version"])

        load_models_by_name(ml_model.name)

        return Response(MLModelSerializer(ml_model).data, status=200)

    
def health_check(request):
    return JsonResponse({
        "status": "ok",
        "service": "ml-service",
        "message": "ML Service is healthy and running!"
    }, status=200)

# Info endpoint explaining how to run the data pipeline
def data_pipeline(request):
    return JsonResponse({
        "status": "info",
        "message": "Data pipeline must be run locally",
        "instructions": "Connect to cloud database and run: python manage.py data_pipeline <start> <end> <interval>",
        "reason": "Pipeline requires significant memory resources (4-8GB)"
    }, status=200)

@csrf_exempt
# Endpoint to manually load a model by name and set it as active
def load_model(request):
    """Manually load a model by name and set it as active"""
    if request.method == "POST":
        try:
            data = json.loads(request.body)
            model_name = data.get("name")
            
            if not model_name:
                return JsonResponse({"error": "Model name required"}, status=400)
            
            # Load the model
            load_models_by_name(model_name)
            
            # Deactivate all models
            MLModel.objects.all().update(is_active=False)
            
            # Set this model as active
            try:
                model = MLModel.objects.get(name=model_name)
                model.is_active = True
                model.save()
            except MLModel.DoesNotExist:
                return JsonResponse({
                    "status": "warning",
                    "message": f"Model '{model_name}' loaded but not found in database"
                }, status=200)
            
            return JsonResponse({
                "status": "success",
                "message": f"Model '{model_name}' loaded and set as active"
            })
        except Exception as e:
            return JsonResponse({"error": str(e)}, status=500)
    
    return JsonResponse({"error": "POST only"}, status=405)

@csrf_exempt
# Endpoint to check if the bus_data table exists and get row count
def data_source(request):
    try:
        with get_pg_conn() as conn, conn.cursor() as cur:
            cur.execute("""
                SELECT EXISTS (
                    SELECT FROM information_schema.tables
                    WHERE table_schema='public' AND table_name='bus_data'
                )
            """)
            table_exists = cur.fetchone()[0]
            row_count = None
            if table_exists:
                cur.execute("SELECT COUNT(*) FROM bus_data")
                row_count = cur.fetchone()[0]
            return JsonResponse({
                "status": "ok",
                "db_host": config("DB_HOST"),
                "db_name": config("ML_DB_NAME"),
                "bus_data_exists": table_exists,
                "row_count": row_count
            }, status=200)
    except Exception as e:
        return JsonResponse({"status": "error", "error": str(e)}, status=500)

@csrf_exempt
# Endpoint to get schema of bus_data table and check for required/unexpected columns
def data_schema(request):
    try:
        with get_pg_conn() as conn, conn.cursor() as cur:
            cur.execute("""
                SELECT column_name, data_type
                FROM information_schema.columns
                WHERE table_schema='public' AND table_name='bus_data'
            """)
            cols = {name: dtype for name, dtype in cur.fetchall()}
            cur.execute("""
                SELECT
                    COUNT(*) FILTER (WHERE ground_truth IS NULL) AS ground_truth_nulls
                FROM bus_data
            """)
            ground_truth_nulls = cur.fetchone()[0]
            missing = [c for c in REQUIRED_COLUMNS if c not in cols]
            unexpected = [c for c in cols if c in DISALLOWED_COLUMNS]

            db_columns = list(cols.keys())
            training_columns = [c for c in db_columns if c not in DISALLOWED_COLUMNS]
            dropped_columns = [c for c in db_columns if c in DISALLOWED_COLUMNS]

            return JsonResponse({
                "status": "ok",
                "columns": db_columns,
                "training_columns": training_columns,
                "dropped_columns": dropped_columns,
                "missing_required": missing,
                "unexpected_columns": unexpected,
                "ground_truth_nulls": ground_truth_nulls,
                "column_types": cols
            }, status=200)
    except Exception as e:
        return JsonResponse({"status": "error", "error": str(e)}, status=500)

@csrf_exempt
# Endpoint to get statistics about ground_truth values in bus_data table
def data_values(request):
    """Range/outlier and class distribution sanity checks."""
    try:
        with get_pg_conn() as conn, conn.cursor() as cur:
            # Raw stats
            cur.execute("""
                SELECT
                    MIN(ground_truth)::float,
                    MAX(ground_truth)::float,
                    COUNT(*) FILTER (WHERE ground_truth < -120) AS early_outliers,
                    COUNT(*) FILTER (WHERE ground_truth > 3600) AS late_outliers,
                    COUNT(*) AS total_rows
                FROM bus_data
            """)
            min_gt, max_gt, early, late, total_rows = cur.fetchone()

            # Converted stats (after outlier removal + binary conversion)
            cur.execute("""
                SELECT
                    MIN(gt_bin)::int,
                    MAX(gt_bin)::int,
                    COUNT(*) FILTER (WHERE gt_bin = 0) AS zeros,
                    COUNT(*) FILTER (WHERE gt_bin = 1) AS ones,
                    COUNT(*) AS converted_rows
                FROM (
                    SELECT
                        CASE WHEN ground_truth > 0 THEN 1 ELSE 0 END AS gt_bin
                    FROM bus_data
                    WHERE ground_truth >= -120
                ) t
            """)
            min_bin, max_bin, zeros, ones, converted_rows = cur.fetchone()

            return JsonResponse({
                "status": "ok",
                "raw": {
                    "min_ground_truth": min_gt,
                    "max_ground_truth": max_gt,
                    "early_outliers": early,
                    "late_outliers": late,
                    "total_rows": total_rows
                },
                "converted": {
                    "min_ground_truth": min_bin,
                    "max_ground_truth": max_bin,
                    "class_counts": {"0": zeros, "1": ones},
                    "converted_rows": converted_rows
                }
            }, status=200)
    except Exception as e:
        return JsonResponse({"status": "error", "error": str(e)}, status=500)

@csrf_exempt
# Endpoint to get data split metadata from the active model version
def data_splits(request):
    version = get_active_version()
    if not version or not version.metrics or "splits" not in version.metrics:
        return JsonResponse({"status": "error", "error": "No split metadata available"}, status=404)

    splits = version.metrics["splits"]
    return JsonResponse({"status": "ok", "splits": splits}, status=200)

@csrf_exempt
# Endpoint to get training metrics and artifact paths from the active model version
def training_metrics(request):
    version = get_active_version()
    if not version or not version.metrics:
        return JsonResponse({"status": "error", "error": "No metrics available"}, status=404)

    reg_exists = Path(version.regression_path).exists()
    cls_exists = Path(version.classification_path).exists()

    return JsonResponse({
        "status": "ok",
        "artifacts": {
            "regression_path": version.regression_path,
            "classification_path": version.classification_path,
            "regression_exists": reg_exists,
            "classification_exists": cls_exists,
        },
        "metrics": version.metrics,
    }, status=200)

