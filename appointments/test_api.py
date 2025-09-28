from django.test import TestCase
from django.contrib.auth.models import User
from django.urls import reverse
from rest_framework.test import APITestCase, APIClient
from rest_framework import status
from rest_framework.authtoken.models import Token
from datetime import date, time, timedelta
from django.utils import timezone
from .models import RendezVous
from patients.models import Patient


class RendezVousAPITestCase(APITestCase):
    """Tests pour l'API des rendez-vous"""
    
    def setUp(self):
        """Configuration initiale pour chaque test"""
        # Créer un utilisateur de test
        self.user = User.objects.create_user(
            username='testuser',
            email='test@example.com',
            password='testpass123'
        )
        
        # Créer un token pour l'authentification
        self.token = Token.objects.create(user=self.user)
        
        # Configurer le client API avec le token
        self.client = APIClient()
        self.client.credentials(HTTP_AUTHORIZATION='Token ' + self.token.key)
        
        # Créer des patients de test
        self.patient1 = Patient.objects.create(
            nom='Dupont',
            prenom='Jean',
            date_naissance=date(1980, 5, 15),
            sexe='M',
            telephone='0123456789',
            created_by=self.user
        )
        
        self.patient2 = Patient.objects.create(
            nom='Martin',
            prenom='Marie',
            date_naissance=date(1990, 8, 20),
            sexe='F',
            telephone='0987654321',
            created_by=self.user
        )
        
        # Créer des rendez-vous de test
        today = timezone.now().date()
        tomorrow = today + timedelta(days=1)
        
        self.rdv1 = RendezVous.objects.create(
            patient=self.patient1,
            date_rdv=today,
            heure_rdv=time(9, 0),
            duree=30,
            type_rdv='consultation',
            status='planifie',
            motif='Consultation de routine'
        )
        
        self.rdv2 = RendezVous.objects.create(
            patient=self.patient2,
            date_rdv=tomorrow,
            heure_rdv=time(14, 30),
            duree=45,
            type_rdv='controle',
            status='confirme',
            motif='Contrôle post-opératoire'
        )
        
        # URLs de base
        self.appointments_url = '/api/v1/appointments/'
        self.appointment_detail_url = f'/api/v1/appointments/{self.rdv1.id}/'
    
    def test_get_appointments_list(self):
        """Test de récupération de la liste des rendez-vous"""
        response = self.client.get(self.appointments_url)
        
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data['count'], 2)
        self.assertEqual(len(response.data['results']), 2)
    
    def test_get_appointment_detail(self):
        """Test de récupération des détails d'un rendez-vous"""
        response = self.client.get(self.appointment_detail_url)
        
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data['patient'], self.patient1.id)
        self.assertEqual(response.data['motif'], 'Consultation de routine')
        self.assertEqual(response.data['status'], 'planifie')
    
    def test_create_appointment(self):
        """Test de création d'un rendez-vous"""
        future_date = timezone.now().date() + timedelta(days=7)
        
        data = {
            'patient': self.patient1.id,
            'date_rdv': future_date.strftime('%Y-%m-%d'),
            'heure_rdv': '10:30:00',
            'duree': 30,
            'type_rdv': 'consultation',
            'status': 'planifie',
            'motif': 'Nouveau rendez-vous'
        }
        
        response = self.client.post(self.appointments_url, data, format='json')
        
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(RendezVous.objects.count(), 3)
        
        # Vérifier les données du nouveau rendez-vous
        new_rdv = RendezVous.objects.get(motif='Nouveau rendez-vous')
        self.assertEqual(new_rdv.patient, self.patient1)
        self.assertEqual(new_rdv.heure_rdv, time(10, 30))
    
    def test_update_appointment(self):
        """Test de modification d'un rendez-vous"""
        data = {
            'motif': 'Motif modifié',
            'duree': 60,
            'notes': 'Notes ajoutées'
        }
        
        response = self.client.patch(self.appointment_detail_url, data, format='json')
        
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        
        # Vérifier les modifications
        self.rdv1.refresh_from_db()
        self.assertEqual(self.rdv1.motif, 'Motif modifié')
        self.assertEqual(self.rdv1.duree, 60)
        self.assertEqual(self.rdv1.notes, 'Notes ajoutées')
    
    def test_delete_appointment(self):
        """Test de suppression d'un rendez-vous"""
        response = self.client.delete(self.appointment_detail_url)
        
        self.assertEqual(response.status_code, status.HTTP_204_NO_CONTENT)
        self.assertEqual(RendezVous.objects.count(), 1)
    
    def test_appointments_today(self):
        """Test de récupération des rendez-vous d'aujourd'hui"""
        response = self.client.get(f'{self.appointments_url}today/')
        
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data), 1)
        self.assertEqual(response.data[0]['id'], self.rdv1.id)
    
    def test_upcoming_appointments(self):
        """Test de récupération des rendez-vous à venir"""
        response = self.client.get(f'{self.appointments_url}upcoming/')
        
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        # Devrait inclure les RDV d'aujourd'hui et de demain
        self.assertGreaterEqual(len(response.data), 1)
    
    def test_calendar_data(self):
        """Test des données pour le calendrier"""
        today = timezone.now().date()
        response = self.client.get(f'{self.appointments_url}calendar/?year={today.year}&month={today.month}')
        
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertIsInstance(response.data, dict)
        
        # Vérifier qu'il y a des données pour aujourd'hui
        today_str = today.strftime('%Y-%m-%d')
        if today_str in response.data:
            self.assertGreater(len(response.data[today_str]), 0)
    
    def test_update_appointment_status(self):
        """Test de mise à jour du statut d'un rendez-vous"""
        data = {'status': 'confirme'}
        
        response = self.client.patch(f'{self.appointment_detail_url}update_status/', data, format='json')
        
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        
        # Vérifier le changement de statut
        self.rdv1.refresh_from_db()
        self.assertEqual(self.rdv1.status, 'confirme')
    
    def test_invalid_status_transition(self):
        """Test de transition de statut invalide"""
        # Essayer de passer de 'planifie' à 'termine' directement
        data = {'status': 'termine'}
        
        response = self.client.patch(f'{self.appointment_detail_url}update_status/', data, format='json')
        
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
    
    def test_appointment_conflicts(self):
        """Test de détection des conflits d'horaires"""
        today = timezone.now().date()
        response = self.client.get(f'{self.appointments_url}conflicts/?date={today.strftime("%Y-%m-%d")}')
        
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertIn('conflicts', response.data)
        self.assertIn('total_appointments', response.data)
    
    def test_quick_create_appointment(self):
        """Test de création rapide d'un rendez-vous"""
        future_date = timezone.now().date() + timedelta(days=5)
        
        data = {
            'patient': self.patient2.id,
            'date_rdv': future_date.strftime('%Y-%m-%d'),
            'heure_rdv': '15:00:00',
            'motif': 'RDV rapide'
        }
        
        response = self.client.post(f'{self.appointments_url}quick_create/', data, format='json')
        
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        
        # Vérifier les valeurs par défaut
        new_rdv = RendezVous.objects.get(motif='RDV rapide')
        self.assertEqual(new_rdv.duree, 30)  # Durée par défaut
        self.assertEqual(new_rdv.type_rdv, 'consultation')  # Type par défaut
        self.assertEqual(new_rdv.status, 'planifie')  # Statut par défaut
    
    def test_appointment_stats(self):
        """Test des statistiques des rendez-vous"""
        response = self.client.get(f'{self.appointments_url}stats/')
        
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data['total'], 2)
        self.assertIn('by_status', response.data)
        self.assertIn('by_type', response.data)
        self.assertIn('upcoming', response.data)
    
    def test_search_appointments(self):
        """Test de recherche de rendez-vous"""
        # Recherche par nom de patient
        response = self.client.get(f'{self.appointments_url}?search=Dupont')
        self.assertEqual(response.data['count'], 1)
        
        # Recherche par motif
        response = self.client.get(f'{self.appointments_url}?search=routine')
        self.assertEqual(response.data['count'], 1)
    
    def test_filter_appointments_by_status(self):
        """Test de filtrage par statut"""
        response = self.client.get(f'{self.appointments_url}?status=planifie')
        self.assertEqual(response.data['count'], 1)
        self.assertEqual(response.data['results'][0]['status'], 'planifie')
    
    def test_filter_appointments_by_type(self):
        """Test de filtrage par type"""
        response = self.client.get(f'{self.appointments_url}?type_rdv=consultation')
        self.assertEqual(response.data['count'], 1)
        self.assertEqual(response.data['results'][0]['type_rdv'], 'consultation')
    
    def test_filter_appointments_by_patient(self):
        """Test de filtrage par patient"""
        response = self.client.get(f'{self.appointments_url}?patient={self.patient1.id}')
        self.assertEqual(response.data['count'], 1)
        self.assertEqual(response.data['results'][0]['patient'], self.patient1.id)
    
    def test_invalid_appointment_data(self):
        """Test avec des données invalides"""
        # Date dans le passé
        past_date = timezone.now().date() - timedelta(days=1)
        
        data = {
            'patient': self.patient1.id,
            'date_rdv': past_date.strftime('%Y-%m-%d'),
            'heure_rdv': '10:00:00',
            'type_rdv': 'consultation'
        }
        
        response = self.client.post(self.appointments_url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        
        # Heure invalide (trop tôt)
        future_date = timezone.now().date() + timedelta(days=1)
        
        data = {
            'patient': self.patient1.id,
            'date_rdv': future_date.strftime('%Y-%m-%d'),
            'heure_rdv': '06:00:00',  # Avant 8h
            'type_rdv': 'consultation'
        }
        
        response = self.client.post(self.appointments_url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
    
    def test_appointment_conflict_detection(self):
        """Test de détection de conflit lors de la création"""
        # Essayer de créer un RDV au même moment qu'un existant
        data = {
            'patient': self.patient1.id,
            'date_rdv': self.rdv1.date_rdv.strftime('%Y-%m-%d'),
            'heure_rdv': self.rdv1.heure_rdv.strftime('%H:%M:%S'),
            'type_rdv': 'consultation'
        }
        
        response = self.client.post(self.appointments_url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
    
    def test_unauthorized_access(self):
        """Test d'accès non autorisé"""
        # Supprimer les credentials
        self.client.credentials()
        
        response = self.client.get(self.appointments_url)
        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)
    
    def test_access_other_user_appointments(self):
        """Test d'accès aux rendez-vous d'un autre utilisateur"""
        # Créer un autre utilisateur avec un patient
        other_user = User.objects.create_user(
            username='otheruser',
            password='otherpass123'
        )
        
        other_patient = Patient.objects.create(
            nom='Autre',
            prenom='Patient',
            date_naissance=date(1975, 1, 1),
            sexe='M',
            telephone='0555666777',
            created_by=other_user
        )
        
        other_rdv = RendezVous.objects.create(
            patient=other_patient,
            date_rdv=timezone.now().date() + timedelta(days=1),
            heure_rdv=time(10, 0),
            type_rdv='consultation'
        )
        
        # Essayer d'accéder au RDV de l'autre utilisateur
        response = self.client.get(f'/api/v1/appointments/{other_rdv.id}/')
        self.assertEqual(response.status_code, status.HTTP_404_NOT_FOUND)
