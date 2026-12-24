"""
Main URL configuration for the ShopIT project.

Routes incoming requests to the Django admin site, account
authentication views, store application views, and REST API endpoints.
Development media files are served when DEBUG is enabled.
"""

from django.contrib import admin
from django.urls import path, include
from django.conf import settings
from django.conf.urls.static import static


urlpatterns = [
    # Routes for the Django administration site.
    path("admin/", admin.site.urls),

    # Routes for registration, authentication, and account management.
    path("accounts/", include("accounts.urls")),

    # Routes for the main store and e-commerce functionality.
    path("", include("store.urls")),

    # Routes for the store REST API.
    path("api/", include("store.api_urls")),
]


# Serve uploaded media files during development.
if settings.DEBUG:
    urlpatterns += static(
        settings.MEDIA_URL,
        document_root=settings.MEDIA_ROOT
    )
