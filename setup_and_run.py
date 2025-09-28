#!/usr/bin/env python
"""
Script pour configurer et lancer l'application Django
"""

import os
import sys
import subprocess

def run_command(command, description):
    """Exécute une commande et affiche le résultat"""
    print(f"\n=== {description} ===")
    try:
        result = subprocess.run(command, shell=True, check=True, capture_output=True, text=True)
        print(f"✅ {description} - Succès")
        if result.stdout:
            print(result.stdout)
        return True
    except subprocess.CalledProcessError as e:
        print(f"❌ {description} - Erreur")
        if e.stdout:
            print("STDOUT:", e.stdout)
        if e.stderr:
            print("STDERR:", e.stderr)
        return False

def main():
    print("🚀 Configuration de l'application de gestion de rendez-vous")
    print("=" * 60)
    
    # Vérifier si nous sommes dans le bon répertoire
    if not os.path.exists('manage.py'):
        print("❌ Erreur: manage.py non trouvé. Assurez-vous d'être dans le bon répertoire.")
        sys.exit(1)
    
    # Étape 1: Installer Django
    if not run_command("pip install Django==4.2.7", "Installation de Django"):
        print("⚠️ Continuons malgré l'erreur d'installation...")
    
    # Étape 2: Créer les migrations
    run_command("python manage.py makemigrations accounts", "Création des migrations accounts")
    run_command("python manage.py makemigrations patients", "Création des migrations patients")
    run_command("python manage.py makemigrations appointments", "Création des migrations appointments")
    run_command("python manage.py makemigrations", "Création des migrations générales")
    
    # Étape 3: Appliquer les migrations
    run_command("python manage.py migrate", "Application des migrations")
    
    # Étape 4: Créer un superutilisateur automatiquement
    print("\n=== Création d'un superutilisateur ===")
    create_superuser_script = '''
from django.contrib.auth.models import User
import os
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'rendez_vous_app.settings')
import django
django.setup()

if not User.objects.filter(username='admin').exists():
    User.objects.create_superuser('admin', 'admin@example.com', 'admin123')
    print("✅ Superutilisateur créé: admin / admin123")
else:
    print("ℹ️ Superutilisateur 'admin' existe déjà")
'''
    
    with open('create_superuser.py', 'w') as f:
        f.write(create_superuser_script)
    
    run_command("python create_superuser.py", "Création du superutilisateur")
    
    # Nettoyer le fichier temporaire
    if os.path.exists('create_superuser.py'):
        os.remove('create_superuser.py')
    
    print("\n" + "=" * 60)
    print("🎉 Configuration terminée !")
    print("\n📋 Informations de connexion:")
    print("   Username: admin")
    print("   Password: admin123")
    print("\n🌐 URLs importantes:")
    print("   Application: http://127.0.0.1:8000/")
    print("   Admin: http://127.0.0.1:8000/admin/")
    print("\n🚀 Lancement du serveur...")
    print("=" * 60)
    
    # Étape 5: Lancer le serveur
    try:
        subprocess.run("python manage.py runserver", shell=True, check=True)
    except KeyboardInterrupt:
        print("\n\n👋 Serveur arrêté. Au revoir !")
    except Exception as e:
        print(f"\n❌ Erreur lors du lancement du serveur: {e}")

if __name__ == '__main__':
    main()
