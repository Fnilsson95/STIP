"""
Utility functions for resource monitoring during data pipeline execution
"""
import psutil
import sys


def check_system_resources(min_memory_gb=2, min_disk_gb=5):
    """
    Check if system has enough resources to continue processing
    
    Args:
        min_memory_gb: Minimum available memory in GB
        min_disk_gb: Minimum available disk space in GB
    
    Returns:
        (can_continue, message): Tuple of boolean and status message
    """
    # Check available memory
    memory = psutil.virtual_memory()
    available_gb = memory.available / (1024**3)
    
    # Check available disk space
    disk = psutil.disk_usage('/')
    disk_free_gb = disk.free / (1024**3)
    
    if available_gb < min_memory_gb:
        return False, f"Low memory: {available_gb:.1f}GB available (need {min_memory_gb}GB)"
    
    if disk_free_gb < min_disk_gb:
        return False, f"Low disk space: {disk_free_gb:.1f}GB available (need {min_disk_gb}GB)"
    
    return True, f"Resources OK: {available_gb:.1f}GB RAM, {disk_free_gb:.1f}GB disk"


def log_resource_usage():
    """Log current resource usage to stdout"""
    memory = psutil.virtual_memory()
    cpu = psutil.cpu_percent(interval=1)
    
    print(f"[RESOURCES] CPU: {cpu}% | RAM: {memory.percent}% ({memory.available / (1024**3):.1f}GB free)")