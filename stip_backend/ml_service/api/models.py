from django.db import models
from decimal import Decimal

# This is the ML model schema file 
class MLModel(models.Model):
    name = models.CharField(max_length=100, unique=True)
    created_at = models.DateTimeField(auto_now_add=True)
    is_active = models.BooleanField(default=False)


    current_version = models.ForeignKey(
        "MLModelVersion",
        related_name="+",
        null=True,
        blank=True,
        on_delete=models.SET_NULL,
    )

    def __str__(self):
        return self.name
    
# this will be a specific trained version of a model
class MLModelVersion(models.Model):

    STATUS_CHOICES = [
        ("training", "Training"),
        ("ready", "Ready"),
        ("failed", "Failed"),
    ]

    model = models.ForeignKey(MLModel, related_name="versions", on_delete=models.CASCADE)
    version = models.DecimalField(
        max_digits=4,
        decimal_places=1
    )
    created_at = models.DateTimeField(auto_now_add=True)

    # where the joblib files live
    regression_path = models.CharField(max_length=255)
    classification_path = models.CharField(max_length=255)

    # this shows metrics and current status of model like MSE or its currently training or ready.
    metrics = models.JSONField(null=True, blank=True)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default="training") # default set to training because when new MLModel is created it usually runs the training code

    class Meta:
        unique_together = ("model", "version")
        ordering = ["-version"]  # we order on the newest first

    def __str__(self):
        return f"{self.model.name} v{self.version}"
