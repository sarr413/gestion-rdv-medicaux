@echo off
echo ========================================
echo   Application de Gestion de Rendez-vous
echo ========================================
echo.

REM Activer l'environnement virtuel si il existe
if exist "venv\Scripts\activate.bat" (
    echo Activation de l'environnement virtuel...
    call venv\Scripts\activate.bat
)

REM Installer Django
echo Installation de Django...
pip install Django==4.2.7

REM Créer et appliquer les migrations
echo Creation des migrations...
python manage.py makemigrations accounts
python manage.py makemigrations patients
python manage.py makemigrations appointments
python manage.py makemigrations

echo Application des migrations...
python manage.py migrate

REM Créer un superutilisateur
echo.
echo Creation d'un compte administrateur...
echo from django.contrib.auth.models import User; import os; os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'rendez_vous_app.settings'); import django; django.setup(); User.objects.filter(username='admin').exists() or User.objects.create_superuser('admin', 'admin@example.com', 'admin123') > create_admin.py
python create_admin.py
del create_admin.py

echo.
echo ========================================
echo   Configuration terminee !
echo ========================================
echo.
echo Informations de connexion:
echo   Username: admin
echo   Password: admin123
echo.
echo URLs importantes:
echo   Application: http://127.0.0.1:8000/
echo   Admin: http://127.0.0.1:8000/admin/
echo.
echo Lancement du serveur...
echo ========================================
echo.

python manage.py runserver

pause
