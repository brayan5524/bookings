# Usamos Python 3.14 slim
FROM python:3.12-slim

# Establecemos el directorio de trabajo
WORKDIR /app

# Evitamos prompts interactivos al instalar paquetes
ENV DEBIAN_FRONTEND=noninteractive

# Instalamos dependencias del sistema
RUN apt-get update && apt-get install -y \
    build-essential \
    libpq-dev \
    curl \
    && rm -rf /var/lib/apt/lists/*

# Copiamos requirements y los instalamos
COPY requirements.txt .
RUN pip install --upgrade pip
RUN pip install -r requirements.txt

# Copiamos todo el proyecto al contenedor
COPY . .

# Exponemos puerto 8000 para Django
EXPOSE 8000

# Comando por defecto (puedes sobrescribirlo en docker-compose)
CMD ["python", "manage.py", "runserver", "0.0.0.0:8000"]
