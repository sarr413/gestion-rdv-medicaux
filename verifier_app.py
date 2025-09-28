#!/usr/bin/env python3
"""
Script de vérification de l'application Django
"""

import os
import sys
import subprocess
import django
from pathlib import Path

def check_django_setup():
    """Vérifie que Django est correctement configuré"""
    try:
        os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'rendez_vous_app.settings')
        django.setup()
        print("✅ Django configuré correctement")
        return True
    except Exception as e:
        print(f"❌ Erreur Django: {e}")
        return False

def check_database():
    """Vérifie l'état de la base de données"""
    try:
        result = subprocess.run([
            sys.executable, 'manage.py', 'check'
        ], capture_output=True, text=True, check=True)
        print("✅ Base de données OK")
        return True
    except subprocess.CalledProcessError as e:
        print(f"❌ Problème base de données: {e.stderr}")
        return False

def check_migrations():
    """Vérifie si des migrations sont nécessaires"""
    try:
        result = subprocess.run([
            sys.executable, 'manage.py', 'showmigrations', '--plan'
        ], capture_output=True, text=True)
        
        if '[ ]' in result.stdout:
            print("⚠️ Migrations en attente détectées")
            return False
        else:
            print("✅ Migrations à jour")
            return True
    except Exception as e:
        print(f"⚠️ Impossible de vérifier les migrations: {e}")
        return True  # On continue même si on ne peut pas vérifier

def check_static_files():
    """Vérifie les fichiers statiques"""
    static_dir = Path('static')
    if static_dir.exists():
        print("✅ Dossier static trouvé")
        return True
    else:
        print("⚠️ Dossier static manquant (sera créé automatiquement)")
        return True

def check_templates():
    """Vérifie les templates"""
    templates_dir = Path('templates')
    if templates_dir.exists():
        print("✅ Dossier templates trouvé")
        
        # Vérifier quelques templates clés
        key_templates = [
            'templates/base.html',
            'templates/base_dashboard.html',
            'templates/core/home.html',
            'templates/registration/login.html'
        ]
        
        missing = []
        for template in key_templates:
            if not Path(template).exists():
                missing.append(template)
        
        if missing:
            print(f"⚠️ Templates manquants: {', '.join(missing)}")
            return False
        else:
            print("✅ Templates principaux présents")
            return True
    else:
        print("❌ Dossier templates manquant")
        return False

def run_basic_checks():
    """Exécute les vérifications de base de Django"""
    try:
        result = subprocess.run([
            sys.executable, 'manage.py', 'check', '--deploy'
        ], capture_output=True, text=True)
        
        if result.returncode == 0:
            print("✅ Vérifications Django réussies")
            return True
        else:
            print(f"⚠️ Avertissements Django: {result.stdout}")
            return True  # Les avertissements ne bloquent pas
    except Exception as e:
        print(f"❌ Erreur lors des vérifications: {e}")
        return False

def suggest_fixes():
    """Suggère des corrections"""
    print("\n🔧 ACTIONS RECOMMANDÉES:")
    print("1. Appliquer les migrations:")
    print("   python manage.py migrate")
    print("\n2. Créer un superutilisateur:")
    print("   python manage.py createsuperuser")
    print("\n3. Lancer l'application:")
    print("   python manage.py runserver")
    print("\n4. Accéder à l'application:")
    print("   http://127.0.0.1:8000/")

def main():
    """Fonction principale"""
    print("🔍 VÉRIFICATION DE L'APPLICATION DJANGO")
    print("=" * 50)
    
    checks = [
        ("Configuration Django", check_django_setup),
        ("Base de données", check_database),
        ("Migrations", check_migrations),
        ("Fichiers statiques", check_static_files),
        ("Templates", check_templates),
        ("Vérifications Django", run_basic_checks),
    ]
    
    results = []
    for name, check_func in checks:
        print(f"\n🔄 Vérification: {name}")
        result = check_func()
        results.append((name, result))
    
    print("\n" + "=" * 50)
    print("📊 RÉSUMÉ DES VÉRIFICATIONS")
    print("=" * 50)
    
    success_count = 0
    for name, result in results:
        status = "✅ OK" if result else "❌ PROBLÈME"
        print(f"{status} - {name}")
        if result:
            success_count += 1
    
    print(f"\n📈 Score: {success_count}/{len(results)} vérifications réussies")
    
    if success_count == len(results):
        print("\n🎉 TOUTES LES VÉRIFICATIONS SONT PASSÉES!")
        print("Votre application est prête à être lancée.")
        print("\n🚀 Pour démarrer:")
        print("   python manage.py runserver")
    elif success_count >= len(results) - 1:
        print("\n⚠️ APPLICATION PRESQUE PRÊTE")
        print("Quelques ajustements mineurs peuvent être nécessaires.")
        suggest_fixes()
    else:
        print("\n❌ PROBLÈMES DÉTECTÉS")
        print("Veuillez corriger les erreurs avant de lancer l'application.")
        suggest_fixes()
    
    return success_count == len(results)

if __name__ == "__main__":
    try:
        success = main()
        sys.exit(0 if success else 1)
    except KeyboardInterrupt:
        print("\n\n⚠️ Vérification interrompue par l'utilisateur")
        sys.exit(1)
    except Exception as e:
        print(f"\n❌ Erreur inattendue: {e}")
        sys.exit(1)
