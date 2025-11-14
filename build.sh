#!/usr/bin/env bash
# Exit on error
set -o errexit

# 1. Instalar todas las dependencias listadas en requirements.txt
pip install -r requirements.txt

# 2. Correr las migraciones de la base de datos
# (Esto crea las tablas en tu base de datos de PostgreSQL en Render)
python manage.py migrate

# 3. Recolectar archivos estáticos (para el panel de admin)
# Whitenoise usará esta carpeta
python manage.py collectstatic --no-input