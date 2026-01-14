from rest_framework import serializers
from .models import MLModel, MLModelVersion

# How the Django REST Framework builds the JSON
class MLModelVersionSerializer(serializers.ModelSerializer):
    class Meta:
        model = MLModelVersion
        fields = [
            "id",
            "version",
            "created_at",
            "regression_path",
            "classification_path",
            "metrics",
            "status",
        ]


class MLModelSerializer(serializers.ModelSerializer):
    current_version = MLModelVersionSerializer(read_only=True)

    class Meta:
        model = MLModel
        fields = ["id", "name", "created_at", "current_version", "is_active"]
