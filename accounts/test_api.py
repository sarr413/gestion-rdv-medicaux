from django.test import TestCase
from django.contrib.auth.models import User
from rest_framework.test import APITestCase, APIClient
from rest_framework import status
from rest_framework.authtoken.models import Token
from datetime import date, timedelta
from django.utils import timezone
from .models import Profile
from patients.models import Patient
from appointments.models import RendezVous


class AuthAPITestCase(APITestCase):
    """Tests pour l'API d'authentification"""
    
    def setUp(self):
        """Configuration initiale pour chaque test"""
        self.user = User.objects.create_user(
            username='testuser',
            email='test@example.com',
            password='testpass123',
            first_name='Test',
            last_name='User'
        )
        
        # Créer un profil pour l'utilisateur
        self.profile = Profile.objects.create(
            user=self.user,
            phone='0123456789',
            specialite='Médecine générale',
            adresse='123 Rue de la Santé'
        )
        
        self.client = APIClient()
        
        # URLs de base
        self.login_url = '/api/v1/auth/login/'
        self.logout_url = '/api/v1/auth/logout/'
        self.me_url = '/api/v1/auth/me/'
    
    def test_login_success(self):
        """Test de connexion réussie"""
        data = {
            'username': 'testuser',
            'password': 'testpass123'
        }
        
        response = self.client.post(self.login_url, data, format='json')
        
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertIn('token', response.data)
        self.assertIn('user', response.data)
        self.assertEqual(response.data['user']['username'], 'testuser')
        self.assertEqual(response.data['message'], 'Connexion réussie')
    
    def test_login_invalid_credentials(self):
        """Test de connexion avec des identifiants invalides"""
        data = {
            'username': 'testuser',
            'password': 'wrongpassword'
        }
        
        response = self.client.post(self.login_url, data, format='json')
        
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
    
    def test_login_missing_data(self):
        """Test de connexion avec des données manquantes"""
        data = {
            'username': 'testuser'
            # password manquant
        }
        
        response = self.client.post(self.login_url, data, format='json')
        
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
    
    def test_logout(self):
        """Test de déconnexion"""
        # D'abord se connecter
        token = Token.objects.create(user=self.user)
        self.client.credentials(HTTP_AUTHORIZATION='Token ' + token.key)
        
        response = self.client.post(self.logout_url)
        
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data['message'], 'Déconnexion réussie')
        
        # Vérifier que le token a été supprimé
        self.assertFalse(Token.objects.filter(user=self.user).exists())
    
    def test_me_endpoint(self):
        """Test de récupération des informations utilisateur"""
        token = Token.objects.create(user=self.user)
        self.client.credentials(HTTP_AUTHORIZATION='Token ' + token.key)
        
        response = self.client.get(self.me_url)
        
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data['username'], 'testuser')
        self.assertEqual(response.data['email'], 'test@example.com')
        self.assertEqual(response.data['full_name'], 'Test User')
        self.assertIn('profile', response.data)
    
    def test_me_unauthorized(self):
        """Test d'accès non autorisé à l'endpoint me"""
        response = self.client.get(self.me_url)
        
        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)


class UserAPITestCase(APITestCase):
    """Tests pour l'API de gestion des utilisateurs"""
    
    def setUp(self):
        """Configuration initiale pour chaque test"""
        self.user = User.objects.create_user(
            username='testuser',
            email='test@example.com',
            password='testpass123',
            first_name='Test',
            last_name='User'
        )
        
        # Créer un profil pour l'utilisateur
        self.profile = Profile.objects.create(
            user=self.user,
            phone='0123456789',
            specialite='Médecine générale',
            adresse='123 Rue de la Santé'
        )
        
        # Créer des données de test (patients et RDV)
        self.patient = Patient.objects.create(
            nom='Dupont',
            prenom='Jean',
            date_naissance=date(1980, 5, 15),
            sexe='M',
            telephone='0123456789',
            created_by=self.user
        )
        
        today = timezone.now().date()
        self.rdv = RendezVous.objects.create(
            patient=self.patient,
            date_rdv=today,
            heure_rdv='09:00:00',
            type_rdv='consultation',
            status='planifie'
        )
        
        # Configuration du client
        self.token = Token.objects.create(user=self.user)
        self.client = APIClient()
        self.client.credentials(HTTP_AUTHORIZATION='Token ' + self.token.key)
        
        # URLs de base
        self.profile_url = '/api/v1/users/profile/'
        self.change_password_url = '/api/v1/users/change_password/'
        self.stats_url = '/api/v1/users/stats/'
        self.dashboard_url = '/api/v1/users/dashboard/'
    
    def test_get_profile(self):
        """Test de récupération du profil"""
        response = self.client.get(self.profile_url)
        
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data['username'], 'testuser')
        self.assertEqual(response.data['profile']['phone'], '0123456789')
        self.assertEqual(response.data['profile']['specialite'], 'Médecine générale')
    
    def test_update_profile(self):
        """Test de mise à jour du profil"""
        data = {
            'first_name': 'Jean',
            'last_name': 'Dupont',
            'email': 'jean.dupont@email.com',
            'profile': {
                'phone': '0987654321',
                'specialite': 'Cardiologie',
                'adresse': '456 Avenue de la Médecine'
            }
        }
        
        response = self.client.put(self.profile_url, data, format='json')
        
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        
        # Vérifier les modifications
        self.user.refresh_from_db()
        self.profile.refresh_from_db()
        
        self.assertEqual(self.user.first_name, 'Jean')
        self.assertEqual(self.user.last_name, 'Dupont')
        self.assertEqual(self.user.email, 'jean.dupont@email.com')
        self.assertEqual(self.profile.phone, '0987654321')
        self.assertEqual(self.profile.specialite, 'Cardiologie')
    
    def test_change_password_success(self):
        """Test de changement de mot de passe réussi"""
        data = {
            'old_password': 'testpass123',
            'new_password': 'newpass456',
            'confirm_password': 'newpass456'
        }
        
        response = self.client.post(self.change_password_url, data, format='json')
        
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data['message'], 'Mot de passe modifié avec succès')
        self.assertIn('new_token', response.data)
        
        # Vérifier que le mot de passe a été changé
        self.user.refresh_from_db()
        self.assertTrue(self.user.check_password('newpass456'))
    
    def test_change_password_wrong_old_password(self):
        """Test de changement de mot de passe avec ancien mot de passe incorrect"""
        data = {
            'old_password': 'wrongpassword',
            'new_password': 'newpass456',
            'confirm_password': 'newpass456'
        }
        
        response = self.client.post(self.change_password_url, data, format='json')
        
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
    
    def test_change_password_mismatch(self):
        """Test de changement de mot de passe avec confirmation incorrecte"""
        data = {
            'old_password': 'testpass123',
            'new_password': 'newpass456',
            'confirm_password': 'differentpass'
        }
        
        response = self.client.post(self.change_password_url, data, format='json')
        
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
    
    def test_user_stats(self):
        """Test des statistiques utilisateur"""
        response = self.client.get(self.stats_url)
        
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data['total_patients'], 1)
        self.assertEqual(response.data['total_appointments'], 1)
        self.assertIn('appointments_today', response.data)
        self.assertIn('recent_patients', response.data)
        self.assertIn('upcoming_appointments', response.data)
    
    def test_dashboard_data(self):
        """Test des données du tableau de bord"""
        response = self.client.get(self.dashboard_url)
        
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertIn('stats', response.data)
        self.assertIn('today_appointments', response.data)
        self.assertIn('alerts', response.data)
        self.assertIn('user', response.data)
        
        # Vérifier les données utilisateur
        self.assertEqual(response.data['user']['username'], 'testuser')
    
    def test_unauthorized_access(self):
        """Test d'accès non autorisé"""
        # Supprimer les credentials
        self.client.credentials()
        
        response = self.client.get(self.profile_url)
        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)
    
    def test_invalid_profile_update(self):
        """Test de mise à jour de profil avec données invalides"""
        data = {
            'email': 'email_invalide',  # Email invalide
            'profile': {
                'phone': '123'  # Téléphone trop court
            }
        }
        
        response = self.client.put(self.profile_url, data, format='json')
        
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
    
    def test_stats_with_multiple_data(self):
        """Test des statistiques avec plus de données"""
        # Créer plus de patients et de RDV
        patient2 = Patient.objects.create(
            nom='Martin',
            prenom='Marie',
            date_naissance=date(1990, 8, 20),
            sexe='F',
            telephone='0987654321',
            created_by=self.user
        )
        
        # RDV cette semaine
        this_week = timezone.now().date() + timedelta(days=2)
        RendezVous.objects.create(
            patient=patient2,
            date_rdv=this_week,
            heure_rdv='14:30:00',
            type_rdv='controle',
            status='confirme'
        )
        
        # RDV ce mois
        this_month = timezone.now().date() + timedelta(days=10)
        RendezVous.objects.create(
            patient=self.patient,
            date_rdv=this_month,
            heure_rdv='10:00:00',
            type_rdv='suivi',
            status='planifie'
        )
        
        response = self.client.get(self.stats_url)
        
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data['total_patients'], 2)
        self.assertEqual(response.data['total_appointments'], 3)
        self.assertGreaterEqual(response.data['appointments_this_week'], 1)
        self.assertGreaterEqual(response.data['appointments_this_month'], 2)
    
    def test_dashboard_with_today_appointments(self):
        """Test du tableau de bord avec des RDV aujourd'hui"""
        response = self.client.get(self.dashboard_url)
        
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        
        # Vérifier qu'il y a des RDV aujourd'hui
        today_appointments = response.data['today_appointments']
        self.assertEqual(len(today_appointments), 1)
        self.assertEqual(today_appointments[0]['patient']['name'], 'DUPONT Jean')
        self.assertEqual(today_appointments[0]['status'], 'planifie')
