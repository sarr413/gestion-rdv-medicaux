Write-Host "=== Application de Gestion de Rendez-vous ===" -ForegroundColor Green
Write-Host ""

# Activer l'environnement virtuel
Write-Host "Activation de l'environnement virtuel..." -ForegroundColor Yellow
& "venv\Scripts\Activate.ps1"

# Installer Django si nécessaire
Write-Host "Installation de Django..." -ForegroundColor Yellow
pip install Django==4.2.7

# Créer les migrations
Write-Host "Création des migrations..." -ForegroundColor Yellow
python manage.py makemigrations

# Appliquer les migrations
Write-Host "Application des migrations..." -ForegroundColor Yellow
python manage.py migrate

# Informations pour l'utilisateur
Write-Host ""
Write-Host "Pour créer un superutilisateur, tapez: python manage.py createsuperuser" -ForegroundColor Cyan
Write-Host ""

# Lancer le serveur
Write-Host "Lancement du serveur..." -ForegroundColor Yellow
Write-Host "Ouvrez votre navigateur à l'adresse: http://127.0.0.1:8000/" -ForegroundColor Green
Write-Host ""

python manage.py runserver
