# Usa una imagen base de Python
FROM python:3.12-slim

# Establece el directorio de trabajo en /app
WORKDIR /app

# Copia el archivo requirements.txt y lo instala
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copia el resto de la aplicación al contenedor
COPY . .

# Exponer el puerto en el que correrá la aplicación (puerto 8000 por defecto para Django)
EXPOSE 8000

# Configura las variables de entorno necesarias
ENV DJANGO_SETTINGS_MODULE=core.settings
ENV PYTHONUNBUFFERED=1

# Ejecuta migraciones y luego inicia el servidor
CMD ["sh", "-c", "python manage.py migrate && gunicorn -c gunicorn-cfg.py core.wsgi:application"]
