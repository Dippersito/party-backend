"""
Django settings para party_backend.
Esta versión está lista para producción y desarrollo local.
"""
from pathlib import Path
import os
import dj_database_url
# Importa la función 'config' de la librería que instalamos
from decouple import config

# Build paths inside the project like this: BASE_DIR / 'subdir'.
BASE_DIR = Path(__file__).resolve().parent.parent

# ---
# CONFIGURACIÓN DE SECRETOS Y DEBUG
# Lee desde el archivo .env (local) o las variables de entorno (Render)
# ---
# config() leerá 'SECRET_KEY' de tu .env o de Render
SECRET_KEY = config('SECRET_KEY')

# El segundo argumento es el valor por defecto si no lo encuentra.
# config(..., cast=bool) convierte el string "True" a un booleano True
DEBUG = config('DEBUG', default=False, cast=bool)


# ---
# CONFIGURACIÓN DE HOSTS Y CORS
# ---
# Lee una lista separada por comas desde .env o Render
ALLOWED_HOSTS_STRING = config('ALLOWED_HOSTS', default='127.0.0.1,localhost')
ALLOWED_HOSTS = [host.strip() for host in ALLOWED_HOSTS_STRING.split(',')]

CORS_ALLOWED_ORIGINS_STRING = config('CORS_ALLOWED_ORIGINS', default='http://localhost:5173')
CORS_ALLOWED_ORIGINS = [origin.strip() for origin in CORS_ALLOWED_ORIGINS_STRING.split(',')]


# Application definition
INSTALLED_APPS = [
    'django.contrib.admin',
    'django.contrib.auth',
    'django.contrib.contenttypes',
    'django.contrib.sessions',
    'django.contrib.messages',
    # Whitenoise para servir archivos estáticos (para el admin de Render)
    'whitenoise.contrib.staticfiles.WhiteNoiseMiddleware',
    'django.contrib.staticfiles',

    'rest_framework',
    'corsheaders',
    'reservations',
    'anymail',
]

MIDDLEWARE = [
    'django.middleware.security.SecurityMiddleware',
    # Whitenoise debe ir después de SecurityMiddleware
    'whitenoise.middleware.WhiteNoiseMiddleware',
    'django.contrib.sessions.middleware.SessionMiddleware',
    'corsheaders.middleware.CorsMiddleware',
    'django.middleware.common.CommonMiddleware',
    'django.middleware.csrf.CsrfViewMiddleware',
    'django.contrib.auth.middleware.AuthenticationMiddleware',
    'django.contrib.messages.middleware.MessageMiddleware',
    'django.middleware.clickjacking.XFrameOptionsMiddleware',
]

ROOT_URLCONF = 'party_backend.urls'

TEMPLATES = [
    {
        'BACKEND': 'django.template.backends.django.DjangoTemplates',
        'DIRS': [],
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

WSGI_APPLICATION = 'party_backend.wsgi.application'


# ---
# BASE DE DATOS (Inteligente)
# ---
# Lee la variable DATABASE_URL del .env (local) o de Render (producción)
DATABASES = {
    'default': dj_database_url.parse(config('DATABASE_URL'))
}


# Password validation
AUTH_PASSWORD_VALIDATORS = [
    {'NAME': 'django.contrib.auth.password_validation.UserAttributeSimilarityValidator'},
    {'NAME': 'django.contrib.auth.password_validation.MinimumLengthValidator'},
    {'NAME': 'django.contrib.auth.password_validation.CommonPasswordValidator'},
    {'NAME': 'django.contrib.auth.password_validation.NumericPasswordValidator'},
]

# ---
# Límite de Cupos
# ---
# config(..., cast=int) convierte el string "80" a un número 80
LISTENING_PARTY_TOTAL_SPOTS = config('LISTENING_PARTY_TOTAL_SPOTS', default=80, cast=int)


# ---
# CONFIGURACIÓN DE EMAIL (Inteligente)
# ---
EMAIL_BACKEND = 'anymail.backends.brevo.EmailBackend'
DEFAULT_FROM_EMAIL = config('DEFAULT_FROM_EMAIL')
ANYMAIL = {
    "BREVO_API_KEY": config('BREVO_API_KEY'),
}

# Internationalization
LANGUAGE_CODE = 'en-us'
TIME_ZONE = 'UTC'
USE_I1N = True
USE_TZ = True


# Static files (CSS, JavaScript, Images)
STATIC_URL = 'static/'
# Lugar donde 'collectstatic' pondrá los archivos (para Render)
STATIC_ROOT = BASE_DIR / 'staticfiles'
# Configuración de Whitenoise
STATICFILES_STORAGE = 'whitenoise.contrib.staticfiles.GzipManifestStaticFilesStorage'


# Default primary key field type
DEFAULT_AUTO_FIELD = 'django.db.models.BigAutoField'