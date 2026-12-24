"""
Project settings for the ShopIT Django application.

This module configures the installed applications, middleware, database,
templates, authentication, static and media files, email, sessions, and API
permissions. Sensitive configuration values are loaded from the project's
.env file.
"""

import os
from pathlib import Path
from dotenv import load_dotenv


# Define the base directory of the Django project.
BASE_DIR = Path(__file__).resolve().parent.parent

# Load environment variables from the .env file in the project directory.
load_dotenv(BASE_DIR / ".env")


# Core security and development settings.
SECRET_KEY = os.getenv("SECRET_KEY")
DEBUG = os.getenv("DEBUG", "False") == "True"
ALLOWED_HOSTS = []


# Register Django's built-in applications and the ShopIT applications.
INSTALLED_APPS = [
    'django.contrib.admin',
    'django.contrib.auth',
    'django.contrib.contenttypes',
    'django.contrib.sessions',
    'django.contrib.messages',
    'django.contrib.staticfiles',

    'accounts',
    'store',

    'rest_framework',
]


# Configure the middleware that processes incoming requests and responses.
MIDDLEWARE = [
    'django.middleware.security.SecurityMiddleware',
    'django.contrib.sessions.middleware.SessionMiddleware',
    'django.middleware.common.CommonMiddleware',
    'django.middleware.csrf.CsrfViewMiddleware',
    'django.contrib.auth.middleware.AuthenticationMiddleware',
    'django.contrib.messages.middleware.MessageMiddleware',
    'django.middleware.clickjacking.XFrameOptionsMiddleware',
]


# Identify the main URL configuration module.
ROOT_URLCONF = 'shopit.urls'


# Configure where Django finds templates and which context processors are used.
TEMPLATES = [
    {
        'BACKEND': 'django.template.backends.django.DjangoTemplates',
        'DIRS': [BASE_DIR / "templates"],
        'APP_DIRS': True,
        'OPTIONS': {
            'context_processors': [
                'django.template.context_processors.request',
                'django.contrib.auth.context_processors.auth',
                'django.contrib.messages.context_processors.messages',
            ],
        },
    },
]


# Specify the WSGI application used to serve the project.
WSGI_APPLICATION = 'shopit.wsgi.application'


# Configure the MariaDB database connection using environment variables.
DATABASES = {
    "default": {
        "ENGINE": "django.db.backends.mysql",
        "NAME": os.getenv("DB_NAME"),
        "USER": os.getenv("DB_USER"),
        "PASSWORD": os.getenv("DB_PASSWORD"),
        "HOST": os.getenv("DB_HOST"),
        "PORT": os.getenv("DB_PORT"),
    }
}


# Configure the password validation rules applied to user passwords.
AUTH_PASSWORD_VALIDATORS = [
    {
        'NAME': 'django.contrib.auth.password_validation.'
        'UserAttributeSimilarityValidator',
    },
    {
        'NAME': 'django.contrib.auth.password_validation.'
        'MinimumLengthValidator',
    },
    {
        'NAME': 'django.contrib.auth.password_validation.'
        'CommonPasswordValidator',
    },
    {
        'NAME': 'django.contrib.auth.password_validation.'
        'NumericPasswordValidator',
    },
]


# Configure language, time zone, and date/time handling.
LANGUAGE_CODE = 'en-us'
TIME_ZONE = 'UTC'
USE_I18N = True
USE_TZ = True


# Configure the URL and directory used to serve static files.
STATIC_URL = 'static/'
STATICFILES_DIRS = [
    BASE_DIR / "static",
]

# Use the custom user model defined in the accounts application.
AUTH_USER_MODEL = "accounts.User"

# Set the pages users are redirected to after logging in and logging out.
LOGIN_REDIRECT_URL = "home"
LOGOUT_REDIRECT_URL = "home"


# Configure the URL and directory used to store uploaded media files.
MEDIA_URL = "/media/"
MEDIA_ROOT = BASE_DIR / "media"


# Configure Django to print development emails in the terminal.
EMAIL_BACKEND = 'django.core.mail.backends.console.EmailBackend'
DEFAULT_FROM_EMAIL = "shopit@example.com"


# Configure session duration and when browser sessions should expire.
SESSION_COOKIE_AGE = 600
SESSION_EXPIRE_AT_BROWSER_CLOSE = True
SESSION_SAVE_EVERY_REQUEST = True


# Configure authentication and default permissions for the REST API.
REST_FRAMEWORK = {
    'DEFAULT_AUTHENTICATION_CLASSES': [
        'rest_framework.authentication.BasicAuthentication',
    ],
    'DEFAULT_PERMISSION_CLASSES': [
        'rest_framework.permissions.IsAuthenticatedOrReadOnly',
    ],
}
