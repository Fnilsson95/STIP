from django.core.management.base import BaseCommand
from api.model_training.training_wrapper import train_models_for_name
from api.models import MLModel, MLModelVersion
from decimal import Decimal
from pathlib import Path
import os


class Command(BaseCommand):
    help = 'Train models locally with configurable row limits and register in database'

    def add_arguments(self, parser):
        parser.add_argument(
            '--model-name',
            type=str,
            default='local_trained',
            help='Name for the model'
        )
        parser.add_argument(
            '--max-rows',
            type=str,
            default='default',
            help='"default" (uses env/1M), "unlimited" (all rows), or a specific number'
        )
        parser.add_argument(
            '--model-version',
            type=str,
            default='1.0',
            help='Version number for the model'
        )
        parser.add_argument(
            '--register-db',
            action='store_true',
            help='Register the model in the database after training'
        )

    def handle(self, *args, **options):
        model_name = options['model_name']
        max_rows_arg = options['max_rows']
        version = Decimal(options['model_version'])
        register_db = options['register_db']
        
        self.stdout.write(f"Starting local training for model: {model_name}")
        self.stdout.write(f"Version: {version}")
        
        # Parse max_rows argument
        if max_rows_arg.lower() == 'default':
            max_rows = None  # Will use env variable or default
            self.stdout.write("Using default row limit (from env or 1M)")
        elif max_rows_arg.lower() in ('unlimited', 'all', 'none'):
            max_rows = -1  # Special value for unlimited
            self.stdout.write("Using UNLIMITED rows (all data)")
        else:
            try:
                max_rows = int(max_rows_arg)
                self.stdout.write(f"Using custom row limit: {max_rows:,}")
            except ValueError:
                self.stderr.write(f"Invalid max-rows value: {max_rows_arg}")
                return
        
        try:
            # Train the models
            self.stdout.write("Training models...")
            results = train_models_for_name(model_name, int(version * 10), max_rows=max_rows)
            
            self.stdout.write(self.style.SUCCESS(
                f"\nTraining completed successfully!"
            ))
            self.stdout.write(f"Results: {results}")
            
            # Check if model files were created
            version_int = int(version * 10)
            base_dir = Path("ml_artifacts") / model_name / f"v{version_int}"
            if not base_dir.exists():
                self.stderr.write(f"Warning: Model directory not found at {base_dir}")
                return
            
            # Register in database if requested
            if register_db:
                self.stdout.write("\nRegistering model in database...")
                try:
                    # Get or create the model
                    model, created = MLModel.objects.get_or_create(
                        name=model_name,
                        defaults={'current_version': None}
                    )
                    
                    if created:
                        self.stdout.write(f"Created new model: {model_name}")
                    else:
                        self.stdout.write(f"Found existing model: {model_name}")
                    
                    # Create the version
                    model_version, version_created = MLModelVersion.objects.get_or_create(
                        model=model,
                        version=version,
                        defaults={
                            'regression_path': results['regression_path'],
                            'classification_path': results['classification_path'],
                            'metrics': results.get('metrics', {}),
                            'status': 'trained'
    }
)
                    
                    if version_created:
                        self.stdout.write(f"Created new version: {version}")
                    else:
                        self.stdout.write(f"Version {version} already exists, updating metrics...")
                        model_version.training_metrics = results
                        model_version.save()
                    
                    # Set as current version if this is the first version
                    if model.current_version is None:
                        model.current_version = model_version
                        model.save()
                        self.stdout.write(f"Set v{version} as current version")
                    
                    self.stdout.write(self.style.SUCCESS(
                        f"\n✓ Model registered in database!"
                    ))
                    self.stdout.write(f"  Model ID: {model.id}")
                    self.stdout.write(f"  Version ID: {model_version.id}")
                    self.stdout.write(f"  Artifact path: {base_dir}")
                    
                    self.stdout.write(self.style.WARNING(
                        f"\nNote: Model files are at {base_dir} on your LOCAL machine."
                    ))
                except Exception as e:
                    self.stderr.write(f"Error registering in database: {e}")
                    import traceback
                    traceback.print_exc()
            else:
                self.stdout.write(self.style.WARNING(
                    f"\nModel trained but NOT registered in database."
                ))
                self.stdout.write(f"Run with --register-db to register it.")
                self.stdout.write(f"Model files saved to: {base_dir}")
            
        except Exception as e:
            self.stderr.write(f"Training failed: {e}")
            import traceback
            traceback.print_exc()