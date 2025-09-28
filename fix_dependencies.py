#!/usr/bin/env python3
"""
Script pour corriger les dépendances manquantes
"""

import subprocess
import sys
import os

def install_package(package):
    """Installe un package Python"""
    try:
        subprocess.check_call([sys.executable, "-m", "pip", "install", package])
        print(f"✅ {package} installé avec succès")
        return True
    except subprocess.CalledProcessError as e:
        print(f"❌ Erreur lors de l'installation de {package}: {e}")
        return False

def main():
    print("🔧 Installation des dépendances manquantes...")
    
    # Liste des packages requis
    packages = [
        "djangorestframework==3.14.0",
        "django-filter==23.3",
        "drf-yasg==1.21.7",
        "django-cors-headers==4.3.1"
    ]
    
    success_count = 0
    for package in packages:
        if install_package(package):
            success_count += 1
    
    print(f"\n📊 Résultat: {success_count}/{len(packages)} packages installés")
    
    if success_count == len(packages):
        print("✅ Toutes les dépendances sont installées!")
        print("\n🚀 Vous pouvez maintenant lancer:")
        print("   python manage.py runserver")
    else:
        print("❌ Certaines dépendances n'ont pas pu être installées.")
        print("Installez-les manuellement avec:")
        for package in packages:
            print(f"   pip install {package}")

if __name__ == "__main__":
    main()
