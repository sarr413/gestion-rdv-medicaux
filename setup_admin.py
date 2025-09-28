#!/usr/bin/env python
"""
Script complet pour configurer l'application et créer admin/admin1234
"""

import os
import subprocess
import sys

def run_command(cmd, description):
    """Exécute une commande et affiche le résultat"""
    print(f"\n=== {description} ===")
    try:
        result = subprocess.run(cmd, shell=True, check=True, capture_output=True, text=True, encoding='utf-8', errors='ignore')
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
    print("🚀 Configuration complète de l'application")
    print("Création d'un admin avec username: admin et password: admin1234")
    print("=" * 60)
    
    # Étape 1: Installer Django
    print("\n1️⃣ Installation de Django...")
    run_command("pip install Django==4.2.7", "Installation Django")
    
    # Étape 2: Créer les migrations
    print("\n2️⃣ Création des migrations...")
    run_command("python manage.py makemigrations accounts", "Migrations accounts")
    run_command("python manage.py makemigrations patients", "Migrations patients")
    run_command("python manage.py makemigrations appointments", "Migrations appointments")
    run_command("python manage.py makemigrations", "Migrations générales")
    
    # Étape 3: Appliquer les migrations
    print("\n3️⃣ Application des migrations...")
    run_command("python manage.py migrate", "Application migrations")
    
    # Étape 4: Créer le superutilisateur
    print("\n4️⃣ Création du superutilisateur...")
    
    # Script pour créer l'admin
    admin_script = '''
import os
import django
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'rendez_vous_app.settings')
django.setup()

from django.contrib.auth.models import User

# Supprimer l'ancien admin s'il existe
if User.objects.filter(username='admin').exists():
    User.objects.filter(username='admin').delete()
    print("Ancien admin supprimé")

# Créer le nouvel admin
admin_user = User.objects.create_superuser(
    username='admin',
    email='admin@example.com',
    password='admin1234'
)

print("✅ Superutilisateur créé avec succès!")
print("Username: admin")
print("Password: admin1234")
'''
    
    # Écrire et exécuter le script
    with open('temp_admin.py', 'w', encoding='utf-8') as f:
        f.write(admin_script)
    
    success = run_command("python temp_admin.py", "Création superutilisateur")
    
    # Nettoyer
    if os.path.exists('temp_admin.py'):
        os.remove('temp_admin.py')
    
    if success:
        print("\n" + "=" * 60)
        print("🎉 CONFIGURATION TERMINÉE AVEC SUCCÈS!")
        print("=" * 60)
        print("📋 Informations de connexion:")
        print("   👤 Username: admin")
        print("   🔐 Password: admin1234")
        print("   📧 Email: admin@example.com")
        print("\n🌐 URLs d'accès:")
        print("   🏠 Application: http://127.0.0.1:8000/")
        print("   ⚙️  Administration: http://127.0.0.1:8000/admin/")
        print("=" * 60)
        
        # Proposer de lancer le serveur
        print("\n🚀 Voulez-vous lancer le serveur maintenant ? (o/n)")
        response = input().lower()
        if response in ['o', 'oui', 'y', 'yes', '']:
            print("\n🌟 Lancement du serveur...")
            print("Ouvrez votre navigateur à: http://127.0.0.1:8000/")
            subprocess.run("python manage.py runserver", shell=True)
    else:
        print("\n❌ Erreur lors de la configuration")

if __name__ == '__main__':
    main()
