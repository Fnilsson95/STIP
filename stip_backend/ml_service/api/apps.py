from django.apps import AppConfig
import sys


class ApiConfig(AppConfig):
    default_auto_field = 'django.db.models.BigAutoField'
    name = 'api'
    
    models_loaded = False

    def ready(self):
        """Load the default model when Django starts"""
        if 'migrate' in sys.argv or 'makemigrations' in sys.argv or ApiConfig.models_loaded:
            return
        
        ApiConfig.models_loaded = True
        
        try:
            from .models import MLModel
            from .views import load_models_by_name
            
            # Try to load the most recently created ready model
            latest_model = MLModel.objects.filter(
                current_version__isnull=False,
                current_version__status='ready'
            ).order_by('-created_at').first()
            
            if latest_model:
                print(f"[STARTUP] Loading model: {latest_model.name}", flush=True)
                load_models_by_name(latest_model.name)
                print(f"[STARTUP] Model loaded successfully!", flush=True)
            else:
                print("[STARTUP] No trained models found", flush=True)
        except Exception as e:
            print(f"[STARTUP] Could not load models: {e}", flush=True)