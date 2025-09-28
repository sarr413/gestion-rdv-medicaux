#!/usr/bin/env python3
"""
Script d'initialisation de la base de données avec des données de test
"""

import os
import sys
import random
from datetime import datetime, timedelta
from django.utils import timezone

def run():
    """Fonction principale"""
    # Configuration de l'environnement Django
    os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'rendez_vous_app.settings')
    import django
    django.setup()

    from django.contrib.auth import get_user_model
    from accounts.models import Profile
    from patients.models import Patient
    from appointments.models import RendezVous
    
    User = get_user_model()
    
    print("🚀 Initialisation de la base de données...")
    
    # Création d'un superutilisateur si inexistant
    if not User.objects.filter(username='admin').exists():
        print("👤 Création du superutilisateur...")
        admin = User.objects.create_superuser(
            username='admin',
            email='admin@example.com',
            password='admin123',
            first_name='Admin',
            last_name='System'
        )
        print(f"✅ Superutilisateur créé: {admin.username}")
    else:
        admin = User.objects.get(username='admin')
        print("ℹ️ Superutilisateur existe déjà")
    
    # Création de quelques utilisateurs de test
    users_data = [
        {'username': 'docteur1', 'email': 'docteur1@example.com', 'first_name': 'Jean', 'last_name': 'Dupont'},
        {'username': 'docteur2', 'email': 'docteur2@example.com', 'first_name': 'Marie', 'last_name': 'Martin'},
    ]
    
    for user_data in users_data:
        if not User.objects.filter(username=user_data['username']).exists():
            user = User.objects.create_user(
                username=user_data['username'],
                email=user_data['email'],
                password='password123',
                first_name=user_data['first_name'],
                last_name=user_data['last_name']
            )
            print(f"✅ Utilisateur créé: {user.username}")
    
    # Création de patients de test
    patients_data = [
        {'prenom': 'Sophie', 'nom': 'Bernard', 'email': 'sophie.bernard@example.com', 'telephone': '0612345678'},
        {'prenom': 'Pierre', 'nom': 'Dubois', 'email': 'pierre.dubois@example.com', 'telephone': '0623456789'},
        {'prenom': 'Julie', 'nom': 'Petit', 'email': 'julie.petit@example.com', 'telephone': '0634567890'},
        {'prenom': 'Thomas', 'nom': 'Robert', 'email': 'thomas.robert@example.com', 'telephone': '0645678901'},
        {'prenom': 'Camille', 'nom': 'Richard', 'email': 'camille.richard@example.com', 'telephone': '0656789012'},
    ]
    
    patients = []
    for patient_data in patients_data:
        patient, created = Patient.objects.get_or_create(
            prenom=patient_data['prenom'],
            nom=patient_data['nom'],
            defaults={
                'email': patient_data['email'],
                'telephone': patient_data['telephone'],
                'created_by': admin
            }
        )
        if created:
            print(f"✅ Patient créé: {patient.prenom} {patient.nom}")
        patients.append(patient)
    
    # Création de rendez-vous de test
    print("📅 Création de rendez-vous de test...")
    
    # Types de rendez-vous
    types_rdv = ['consultation', 'controle', 'suivi', 'urgence']
    
    # Statuts possibles
    statuts = ['planifie', 'confirme', 'termine', 'annule']
    
    # Création de 20 rendez-vous aléatoires
    for i in range(20):
        # Date aléatoire dans les 30 prochains jours
        date_rdv = timezone.now() + timedelta(days=random.randint(0, 30))
        
        # Heure aléatoire entre 8h et 18h
        heure_rdv = timezone.datetime(
            year=date_rdv.year,
            month=date_rdv.month,
            day=date_rdv.day,
            hour=random.randint(8, 17),
            minute=random.choice([0, 15, 30, 45]),
            tzinfo=timezone.get_current_timezone()
        )
        
        rdv = RendezVous.objects.create(
            patient=random.choice(patients),
            date_rdv=date_rdv.date(),
            heure_rdv=heure_rdv.time(),
            type_rdv=random.choice(types_rdv),
            status=random.choices(
                statuts,
                weights=[0.3, 0.4, 0.2, 0.1],  # Plus de chances d'être planifié ou confirmé
                k=1
            )[0],
            motif=f"Motif du rendez-vous {i+1}",
            notes=f"Notes pour le rendez-vous {i+1}",
            created_by=admin
        )
        print(f"   - Rendez-vous créé: {rdv.patient} le {rdv.date_rdv} à {rdv.heure_rdv}")
    
    print("\n🎉 Base de données initialisée avec succès!")
    print("\n🔑 Identifiants de test:")
    print(f"   - Superutilisateur: admin / admin123")
    print(f"   - Docteur: docteur1 / password123")
    print("\n🚀 Pour démarrer l'application:")
    print("   python manage.py runserver")
    print("\n🌐 Accès:")
    print("   - Application: http://127.0.0.1:8000/")
    print("   - Admin: http://127.0.0.1:8000/admin/")

if __name__ == "__main__":
    try:
        run()
    except Exception as e:
        print(f"❌ Erreur lors de l'initialisation: {e}", file=sys.stderr)
        sys.exit(1)
