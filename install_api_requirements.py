#!/usr/bin/env python3
"""
Script d'installation des dépendances pour l'API REST
"""

import subprocess
import sys
import os

def run_command(command, description):
    """Exécute une commande et affiche le résultat"""
    print(f"\n🔄 {description}...")
    try:
        result = subprocess.run(command, shell=True, check=True, capture_output=True, text=True)
        print(f"✅ {description} - Succès")
        return True
    except subprocess.CalledProcessError as e:
        print(f"❌ {description} - Erreur: {e}")
        print(f"Sortie d'erreur: {e.stderr}")
        return False

def main():
    """Installation des dépendances de l'API"""
    print("🚀 Installation des dépendances pour l'API REST")
    print("=" * 50)
    
    # Liste des packages à installer
    packages = [
        "djangorestframework==3.14.0",
        "django-filter==23.3",
        "drf-yasg==1.21.7",
        "django-cors-headers==4.3.1",
        "Pillow==10.0.1",  # Pour les images si nécessaire
        "python-decouple==3.8",  # Pour la gestion des variables d'environnement
    ]
    
    print(f"📦 Packages à installer: {len(packages)}")
    for package in packages:
        print(f"  - {package}")
    
    print("\n" + "=" * 50)
    
    # Installation des packages
    success_count = 0
    for package in packages:
        if run_command(f"pip install {package}", f"Installation de {package}"):
            success_count += 1
    
    print("\n" + "=" * 50)
    print(f"📊 Résultats: {success_count}/{len(packages)} packages installés avec succès")
    
    if success_count == len(packages):
        print("✅ Toutes les dépendances ont été installées avec succès!")
        
        # Créer le fichier requirements.txt pour l'API
        print("\n🔄 Création du fichier requirements_api.txt...")
        try:
            with open('requirements_api.txt', 'w', encoding='utf-8') as f:
                f.write("# Dépendances pour l'API REST\n")
                f.write("# Installation: pip install -r requirements_api.txt\n\n")
                for package in packages:
                    f.write(f"{package}\n")
                
                # Ajouter les dépendances Django de base
                f.write("\n# Dépendances Django de base\n")
                f.write("Django>=4.2.0,<5.0\n")
                f.write("python-dotenv==1.0.0\n")
            
            print("✅ Fichier requirements_api.txt créé avec succès!")
        except Exception as e:
            print(f"❌ Erreur lors de la création du fichier requirements: {e}")
        
        print("\n🔧 Prochaines étapes:")
        print("1. Exécuter les migrations: python manage.py migrate")
        print("2. Créer un superutilisateur: python manage.py createsuperuser")
        print("3. Lancer le serveur: python manage.py runserver")
        print("4. Accéder à la documentation API: http://127.0.0.1:8000/api/v1/")
        
    else:
        print("❌ Certaines dépendances n'ont pas pu être installées.")
        print("Vérifiez votre connexion internet et réessayez.")
        return False
    
    return True

if __name__ == "__main__":
    try:
        success = main()
        sys.exit(0 if success else 1)
    except KeyboardInterrupt:
        print("\n\n⚠️ Installation interrompue par l'utilisateur")
        sys.exit(1)
    except Exception as e:
        print(f"\n❌ Erreur inattendue: {e}")
        sys.exit(1)
