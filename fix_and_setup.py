#!/usr/bin/env python
"""
Script pour corriger et configurer complètement l'application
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
    print("🔧 Correction et configuration complète de l'application")
    print("=" * 60)
    
    # Étape 1: Supprimer l'ancienne base de données
    if os.path.exists('db.sqlite3'):
        os.remove('db.sqlite3')
        print("✅ Ancienne base de données supprimée")
    
    # Étape 2: Supprimer les anciens fichiers de migration
    migration_dirs = ['accounts/migrations', 'patients/migrations', 'appointments/migrations']
    for dir_path in migration_dirs:
        if os.path.exists(dir_path):
            for file in os.listdir(dir_path):
                if file.endswith('.py') and file != '__init__.py':
                    os.remove(os.path.join(dir_path, file))
                    print(f"✅ Migration supprimée: {dir_path}/{file}")
    
    # Étape 3: Créer les répertoires de migration s'ils n'existent pas
    for dir_path in migration_dirs:
        os.makedirs(dir_path, exist_ok=True)
        init_file = os.path.join(dir_path, '__init__.py')
        if not os.path.exists(init_file):
            with open(init_file, 'w') as f:
                f.write('')
            print(f"✅ Créé: {init_file}")
    
    # Étape 4: Créer les migrations pour chaque app
    print("\n2️⃣ Création des migrations...")
    run_command("python manage.py makemigrations accounts", "Migrations accounts")
    run_command("python manage.py makemigrations patients", "Migrations patients")
    run_command("python manage.py makemigrations appointments", "Migrations appointments")
    
    # Étape 5: Appliquer toutes les migrations
    print("\n3️⃣ Application des migrations...")
    run_command("python manage.py migrate", "Application de toutes les migrations")
    
    # Étape 6: Créer le superutilisateur
    print("\n4️⃣ Création du superutilisateur...")
    
    # Script pour créer l'admin sans les signaux qui posent problème
    admin_script = '''
import os
import django
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'rendez_vous_app.settings')
django.setup()

from django.contrib.auth.models import User
from accounts.models import Profile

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

# Créer le profil manuellement
profile, created = Profile.objects.get_or_create(
    user=admin_user,
    defaults={
        'specialite': 'Médecin généraliste',
        'phone': '0123456789'
    }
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
        print("   ⚙️ Administration: http://127.0.0.1:8000/admin/")
        print("=" * 60)
        
        # Proposer de lancer le serveur
        print("\n🚀 Lancer le serveur maintenant ? (o/n)")
        try:
            response = input().lower()
            if response in ['o', 'oui', 'y', 'yes', '']:
                print("\n🌟 Lancement du serveur...")
                print("Ouvrez votre navigateur à: http://127.0.0.1:8000/")
                subprocess.run("python manage.py runserver", shell=True)
        except KeyboardInterrupt:
            print("\n👋 Configuration terminée. Vous pouvez lancer le serveur avec: python manage.py runserver")
    else:
        print("\n❌ Erreur lors de la configuration")

if __name__ == '__main__':
    main()
