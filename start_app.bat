@echo off
echo === Application de Gestion de Rendez-vous ===
echo.

REM Activer l'environnement virtuel
echo Activation de l'environnement virtuel...
call venv\Scripts\activate.bat

REM Installer les dépendances si nécessaire
echo Installation des dépendances...
pip install Django==4.2.7

REM Créer les migrations
echo Création des migrations...
python manage.py makemigrations

REM Appliquer les migrations
echo Application des migrations...
python manage.py migrate

REM Créer un superutilisateur si nécessaire
echo.
echo Pour créer un superutilisateur, tapez: python manage.py createsuperuser
echo.

REM Lancer le serveur
echo Lancement du serveur...
echo Ouvrez votre navigateur à l'adresse: http://127.0.0.1:8000/
echo.
python manage.py runserver

pause
