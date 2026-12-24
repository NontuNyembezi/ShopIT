"""
ASGI configuration for the ShopIT project.

Exposes the ASGI application callable used by ASGI-compatible
web servers to serve the Django application.
"""

import os

from django.core.asgi import get_asgi_application


os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'shopit.settings')

application = get_asgi_application()
