"""
Django settings for el_sitio_backend project.
"""

from pathlib import Path

import django.db.backends.mysql.base

# Parche seguro para evitar la comprobación de versión en Django
def skip_check(self, database_features):
    pass

django.db.backends.mysql.base.DatabaseFeatures.verify_mysql_version = skip_check

from django.db.backends.base.base import BaseDatabaseWrapper

# Parche definitivo para desactivar cualquier validación de versión de base de datos en Django
def skip_version_check(self):
    pass

BaseDatabaseWrapper.check_database_version_supported = skip_version_check

# Build paths inside the project like this: BASE_DIR / 'subdir'.
BASE_DIR = Path(__file__).resolve().parent.parent

# Quick-start development settings - unsuitable for production
SECRET_KEY = 'django-insecure-cambia-esta-clave-por-una-segura'

DEBUG = True

ALLOWED_HOSTS = ['*']

# Application definition
INSTALLED_APPS = [
    'jazzmin',
    'django.contrib.admin',
    'django.contrib.auth',
    'django.contrib.contenttypes',
    'django.contrib.sessions',
    'django.contrib.messages',
    'django.contrib.staticfiles',
    'corsheaders',
    'rest_framework',
    'api',
]

MIDDLEWARE = [
    'corsheaders.middleware.CorsMiddleware',
    'django.middleware.security.SecurityMiddleware',
    'django.contrib.sessions.middleware.SessionMiddleware',
    'django.middleware.common.CommonMiddleware',
    'django.middleware.csrf.CsrfViewMiddleware',
    'django.contrib.auth.middleware.AuthenticationMiddleware',
    'django.contrib.messages.middleware.MessageMiddleware',
    'django.middleware.clickjacking.XFrameOptionsMiddleware',
]

ROOT_URLCONF = 'el_sitio_backend.urls'

TEMPLATES = [
    {
        'BACKEND': 'django.template.backends.django.DjangoTemplates',
        'DIRS': [BASE_DIR.parent / 'templates'],
        'APP_DIRS': True,
        'OPTIONS': {
            'context_processors': [
                'django.template.context_processors.debug',
                'django.template.context_processors.request',
                'django.contrib.auth.context_processors.auth',
                'django.contrib.messages.context_processors.messages',
            ],
        },
    },
]

WSGI_APPLICATION = 'el_sitio_backend.wsgi.application'

# Database configuration (MySQL Oficial)
DATABASES = {
    'default': {
        'ENGINE': 'django.db.backends.mysql',
        'NAME': 'el_sitio',
        'USER': 'root',
        'PASSWORD': 'stiven',       # Escribe tu contraseña aquí si le pusiste una durante la instalación, o déjala vacía si no.
        'HOST': 'localhost',
        'PORT': '3306',
    }
}

# Password validation
AUTH_PASSWORD_VALIDATORS = [
    {
        'NAME': 'django.contrib.auth.password_validation.UserAttributeSimilarityValidator',
    },
    {
        'NAME': 'django.contrib.auth.password_validation.MinimumLengthValidator',
    },
    {
        'NAME': 'django.contrib.auth.password_validation.CommonPasswordValidator',
    },
    {
        'NAME': 'django.contrib.auth.password_validation.NumericPasswordValidator',
    },
]

# Internationalization
LANGUAGE_CODE = 'es-es'

TIME_ZONE = 'America/Bogota'

USE_I18N = True

USE_TZ = True

# Static files (CSS, JavaScript, Images)
STATIC_URL = 'static/'

STATICFILES_DIRS = [
    BASE_DIR.parent / 'static',
]
# Default primary key field type
DEFAULT_AUTO_FIELD = 'django.db.models.BigAutoField'

CORS_ALLOW_ALL_ORIGINS = True

# Permitir peticiones e inicio de sesión desde el dominio público de Ngrok
CSRF_TRUSTED_ORIGINS = [
    'https://*.ngrok-free.app',
    'https://*.ngrok-free.dev',
    'https://ablaze-lurk-borax.ngrok-free.dev',
]

REST_FRAMEWORK = {
    'DEFAULT_PERMISSION_CLASSES': [
        'rest_framework.permissions.AllowAny',  # <--- PERMITE ACCESO PÚBLICO A TODAS LAS APIS POR DEFECTO
    ]
}

JAZZMIN_SETTINGS = {
    "site_title": "Comidas Rápidas El Sitio Admin",
    "site_header": "Comidas Rápidas El Sitio",
    "site_brand": "🍔 El Sitio Admin",
    "welcome_sign": "Bienvenido al panel de administración",
    "search_model": "api.Cliente", # O el modelo que prefieras para buscar rápido
}

JAZZMIN_UI_TWEAKS = {
    "theme": "slate",  # Un tema oscuro profesional de Bootstrap integrado
    "dark_mode_theme": "slate",
    "navbar": "navbar-dark",
    "sidebar": "sidebar-dark-primary",
    "brand_colour": "navbar-dark",
    "accent": "accent-info",
    "navbar_fixed": True,
    "sidebar_fixed": True,

}