import os
import sys
import subprocess

def run_cmd(cmd):
    print(f"Execution: {cmd}")
    result = subprocess.run(cmd, shell=True, capture_output=True, text=True)
    if result.stdout:
        print(result.stdout)
    if result.stderr:
        print(result.stderr)
    return result.returncode == 0

print("Configuration de l'application...")

# Etape 1: Installer Django
print("\n1. Installation de Django...")
run_cmd("pip install Django==4.2.7")

# Etape 2: Migrations
print("\n2. Creation des migrations...")
run_cmd("python manage.py makemigrations accounts")
run_cmd("python manage.py makemigrations patients") 
run_cmd("python manage.py makemigrations appointments")
run_cmd("python manage.py makemigrations")

print("\n3. Application des migrations...")
run_cmd("python manage.py migrate")

# Etape 3: Creer superuser
print("\n4. Creation du superutilisateur...")
create_user_script = """
import os
import django
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'rendez_vous_app.settings')
django.setup()
from django.contrib.auth.models import User
if not User.objects.filter(username='admin').exists():
    User.objects.create_superuser('admin', 'admin@example.com', 'admin123')
    print('Superutilisateur cree: admin/admin123')
else:
    print('Superutilisateur existe deja')
"""

with open('temp_create_user.py', 'w') as f:
    f.write(create_user_script)

run_cmd("python temp_create_user.py")
os.remove('temp_create_user.py')

print("\n" + "="*50)
print("Configuration terminee!")
print("Username: admin")
print("Password: admin123")
print("URL: http://127.0.0.1:8000/")
print("Admin: http://127.0.0.1:8000/admin/")
print("="*50)

print("\nLancement du serveur...")
subprocess.run("python manage.py runserver", shell=True)
