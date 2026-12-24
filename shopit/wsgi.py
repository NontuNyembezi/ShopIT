"""
WSGI configuration for the ShopIT project.

Exposes the WSGI application callable used by WSGI-compatible
web servers to serve the Django application.
"""

import os

from django.core.wsgi import get_wsgi_application


os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'shopit.settings')

application = get_wsgi_application()
