#!/usr/bin/env python
"""
Script d'initialisation pour l'application de gestion de rendez-vous
"""

import os
import sys
import django
from django.core.management import execute_from_command_line

def setup_django():
    """Configure Django settings"""
    os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'rendez_vous_app.settings')
    django.setup()

def create_sample_data():
    """Crée des données d'exemple pour tester l'application"""
    from django.contrib.auth.models import User
    from patients.models import Patient
    from appointments.models import RendezVous
    from datetime import datetime, timedelta
    
    print("Création des données d'exemple...")
    
    # Créer un utilisateur de test si il n'existe pas
    if not User.objects.filter(username='docteur').exists():
        user = User.objects.create_user(
            username='docteur',
            email='docteur@example.com',
            password='motdepasse123',
            first_name='Dr.',
            last_name='Martin'
        )
        print(f"Utilisateur créé: {user.username}")
    else:
        user = User.objects.get(username='docteur')
        print(f"Utilisateur existant: {user.username}")
    
    # Créer des patients d'exemple
    patients_data = [
        {
            'nom': 'Dupont',
            'prenom': 'Jean',
            'date_naissance': datetime(1980, 5, 15).date(),
            'sexe': 'M',
            'telephone': '0123456789',
            'email': 'jean.dupont@email.com',
            'profession': 'Ingénieur'
        },
        {
            'nom': 'Martin',
            'prenom': 'Marie',
            'date_naissance': datetime(1975, 8, 22).date(),
            'sexe': 'F',
            'telephone': '0987654321',
            'email': 'marie.martin@email.com',
            'profession': 'Professeure'
        },
        {
            'nom': 'Durand',
            'prenom': 'Pierre',
            'date_naissance': datetime(1990, 12, 3).date(),
            'sexe': 'M',
            'telephone': '0147258369',
            'profession': 'Étudiant'
        }
    ]
    
    created_patients = []
    for patient_data in patients_data:
        patient, created = Patient.objects.get_or_create(
            docteur=user,
            nom=patient_data['nom'],
            prenom=patient_data['prenom'],
            defaults=patient_data
        )
        if created:
            print(f"Patient créé: {patient.full_name}")
        else:
            print(f"Patient existant: {patient.full_name}")
        created_patients.append(patient)
    
    # Créer des rendez-vous d'exemple
    today = datetime.now().date()
    appointments_data = [
        {
            'patient': created_patients[0],
            'date_rdv': datetime.combine(today, datetime.min.time()),
            'heure_rdv': datetime.strptime('09:00', '%H:%M').time(),
            'type_rdv': 'consultation',
            'motif': 'Consultation de routine',
            'status': 'confirme'
        },
        {
            'patient': created_patients[1],
            'date_rdv': datetime.combine(today, datetime.min.time()),
            'heure_rdv': datetime.strptime('14:30', '%H:%M').time(),
            'type_rdv': 'controle',
            'motif': 'Contrôle post-opératoire',
            'status': 'planifie'
        },
        {
            'patient': created_patients[2],
            'date_rdv': datetime.combine(today + timedelta(days=1), datetime.min.time()),
            'heure_rdv': datetime.strptime('10:15', '%H:%M').time(),
            'type_rdv': 'suivi',
            'motif': 'Suivi traitement',
            'status': 'planifie'
        }
    ]
    
    for rdv_data in appointments_data:
        rdv, created = RendezVous.objects.get_or_create(
            docteur=user,
            patient=rdv_data['patient'],
            date_rdv=rdv_data['date_rdv'],
            heure_rdv=rdv_data['heure_rdv'],
            defaults=rdv_data
        )
        if created:
            print(f"Rendez-vous créé: {rdv}")
        else:
            print(f"Rendez-vous existant: {rdv}")
    
    print("\nDonnées d'exemple créées avec succès!")
    print("\nVous pouvez maintenant vous connecter avec:")
    print("Username: docteur")
    print("Password: motdepasse123")

def main():
    """Fonction principale"""
    print("=== Initialisation de l'application de gestion de rendez-vous ===\n")
    
    # Vérifier si Django est installé
    try:
        import django
        print(f"Django version: {django.get_version()}")
    except ImportError:
        print("Erreur: Django n'est pas installé.")
        print("Veuillez installer les dépendances avec: pip install -r requirements.txt")
        sys.exit(1)
    
    setup_django()
    
    print("\n1. Création des migrations...")
    execute_from_command_line(['manage.py', 'makemigrations'])
    
    print("\n2. Application des migrations...")
    execute_from_command_line(['manage.py', 'migrate'])
    
    print("\n3. Création des données d'exemple...")
    create_sample_data()
    
    print("\n=== Initialisation terminée ===")
    print("\nPour démarrer l'application:")
    print("python manage.py runserver")
    print("\nPuis ouvrez votre navigateur à l'adresse: http://127.0.0.1:8000/")

if __name__ == '__main__':
    main()
