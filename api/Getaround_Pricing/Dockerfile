FROM continuumio/miniconda3

# Installer dépendances système
RUN apt-get update && apt-get install -y  nano curl

# Créer utilisateur
RUN useradd -m -u 1000 user
USER user

# Définir répertoire
WORKDIR /home/user/app

# Copier fichiers
COPY --chown=user . .

# Installer requirements
RUN pip install --upgrade pip && pip install -r requirements.txt

# Corriger le PATH pour les binaires installés en mode --user
ENV PATH="/home/user/.local/bin:${PATH}"

# Lancer l'app FastAPI
CMD ["uvicorn", "app:app", "--host", "0.0.0.0", "--port", "7860"]


