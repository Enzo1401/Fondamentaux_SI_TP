# Image de base Python légère
FROM python:3.12-slim

# Répertoire de travail dans le conteneur
WORKDIR /app

# Copie et installation des dépendances
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copie du code source
COPY . .

# Version de l'application (commit court), injectée par le pipeline
ARG APP_VERSION=dev
ENV APP_VERSION=${APP_VERSION}

# Exposition du port interne de l'API
EXPOSE 8000

# Commande de démarrage (écoute sur 0.0.0.0 pour Docker)
CMD ["python", "app.py"]
