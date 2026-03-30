# 1. Utilise une image de base légère avec Python 3.11
FROM python:3.11-slim

# 2. Définit le dossier de travail à l'intérieur du conteneur
# C'est ici que ton code sera copié
WORKDIR /app

# 3. Installe les dépendances système nécessaires pour PostgreSQL (psycopg2)
RUN apt-get update && apt-get install -y \
    libpq-dev \
    gcc \
    && rm -rf /var/lib/apt/lists/*

# 4. Copie d'abord le fichier des bibliothèques pour optimiser le cache Docker
COPY requirements.txt .

# 5. Installe les bibliothèques Python (Flask, SQLAlchemy, etc.)
RUN pip install --no-cache-dir -r requirements.txt

# 6. Copie tout le contenu du dossier local "app" dans le conteneur
COPY . .

# 7. Crée le dossier qui recevra les fichiers envoyés par les utilisateurs
# Ce dossier sera lié au volume défini dans docker-compose.yml
RUN mkdir -p /app/storage

# 8. Informe Docker que l'application écoute sur le port 5000
EXPOSE 5000

# 9. La commande qui lance ton application Flask au démarrage du conteneur
CMD ["python", "app.py"]