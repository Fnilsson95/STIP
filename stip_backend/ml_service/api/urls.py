from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import (
    MLModelViewSet,
    health_check,
    data_pipeline,
    predict_trip,
    load_model,
    data_source,
    data_schema,
    data_values,
    data_splits,
    training_metrics,
)

router = DefaultRouter()
router.register(r"models", MLModelViewSet, basename="mlmodel")

urlpatterns = [
    path("health/", health_check, name="health_check"),
    path("data-pipeline/", data_pipeline, name="data_pipeline"),
    path("predict/", predict_trip, name="predict_trip"),
    path("load-model/", load_model, name="load_model"),  
    path("data/source/", data_source, name="data_source"),
    path("data/schema/", data_schema, name="data_schema"),
    path("data/values/", data_values, name="data_values"),
    path("data/splits/", data_splits, name="data_splits"),
    path("training/metrics/", training_metrics, name="training_metrics"),
    path("", include(router.urls)),
]
