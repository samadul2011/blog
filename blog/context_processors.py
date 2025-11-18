# blog/context_processors.py
from django.db import OperationalError, ProgrammingError
from .models import Category

def categories(request):
    """
    Safely provide all categories to every template.
    Handles cases where DB isn't ready (e.g., during migration or 404).
    """
    try:
        all_categories = Category.objects.all().order_by('name')
    except (OperationalError, ProgrammingError, AttributeError):
        # If DB isn't ready or model isn't available, return empty list
        all_categories = []
    return {'all_categories': all_categories}