#!/usr/bin/env python
"""
Script pour créer un administrateur avec nom: admin et mot de passe: admin1234
"""

import os
import sys
import django

# Configuration de Django
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'rendez_vous_app.settings')

try:
    django.setup()
    from django.contrib.auth.models import User
    
    # Vérifier si l'utilisateur existe déjà
    if User.objects.filter(username='admin').exists():
        print("❌ L'utilisateur 'admin' existe déjà.")
        
        # Proposer de le supprimer et recréer
        response = input("Voulez-vous le supprimer et le recréer ? (o/n): ")
        if response.lower() in ['o', 'oui', 'y', 'yes']:
            User.objects.filter(username='admin').delete()
            print("✅ Ancien utilisateur supprimé.")
        else:
            print("❌ Opération annulée.")
            sys.exit(0)
    
    # Créer le nouvel administrateur
    admin_user = User.objects.create_superuser(
        username='admin',
        email='admin@example.com',
        password='admin1234'
    )
    
    print("🎉 Superutilisateur créé avec succès !")
    print("=" * 40)
    print("📋 Informations de connexion :")
    print("   Username: admin")
    print("   Password: admin1234")
    print("   Email: admin@example.com")
    print("=" * 40)
    print("🌐 URLs d'accès :")
    print("   Application: http://127.0.0.1:8000/")
    print("   Administration: http://127.0.0.1:8000/admin/")
    print("=" * 40)
    
except Exception as e:
    print(f"❌ Erreur lors de la création de l'administrateur: {e}")
    print("\n💡 Assurez-vous que :")
    print("   1. L'environnement virtuel est activé")
    print("   2. Django est installé")
    print("   3. Les migrations ont été appliquées")
    sys.exit(1)
