from django.test import TestCase
from django.contrib.auth.models import User
from django.urls import reverse
from rest_framework.test import APITestCase, APIClient
from rest_framework import status
from rest_framework.authtoken.models import Token
from datetime import date, timedelta
from .models import Patient


class PatientAPITestCase(APITestCase):
    """Tests pour l'API des patients"""
    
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
            email='jean.dupont@email.com',
            created_by=self.user
        )
        
        self.patient2 = Patient.objects.create(
            nom='Martin',
            prenom='Marie',
            date_naissance=date(1990, 8, 20),
            sexe='F',
            telephone='0987654321',
            email='marie.martin@email.com',
            created_by=self.user
        )
        
        # URLs de base
        self.patients_url = '/api/v1/patients/'
        self.patient_detail_url = f'/api/v1/patients/{self.patient1.id}/'
    
    def test_get_patients_list(self):
        """Test de récupération de la liste des patients"""
        response = self.client.get(self.patients_url)
        
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data['count'], 2)
        self.assertEqual(len(response.data['results']), 2)
    
    def test_get_patient_detail(self):
        """Test de récupération des détails d'un patient"""
        response = self.client.get(self.patient_detail_url)
        
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data['nom'], 'Dupont')
        self.assertEqual(response.data['prenom'], 'Jean')
        self.assertEqual(response.data['full_name'], 'DUPONT Jean')
    
    def test_create_patient(self):
        """Test de création d'un patient"""
        data = {
            'nom': 'Nouveau',
            'prenom': 'Patient',
            'date_naissance': '1985-03-10',
            'sexe': 'M',
            'telephone': '0111222333',
            'email': 'nouveau.patient@email.com'
        }
        
        response = self.client.post(self.patients_url, data, format='json')
        
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(Patient.objects.count(), 3)
        
        # Vérifier que le patient est associé à l'utilisateur connecté
        new_patient = Patient.objects.get(email='nouveau.patient@email.com')
        self.assertEqual(new_patient.created_by, self.user)
    
    def test_update_patient(self):
        """Test de modification d'un patient"""
        data = {
            'nom': 'Dupont',
            'prenom': 'Jean-Claude',
            'telephone': '0123456790'
        }
        
        response = self.client.patch(self.patient_detail_url, data, format='json')
        
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        
        # Vérifier les modifications
        self.patient1.refresh_from_db()
        self.assertEqual(self.patient1.prenom, 'Jean-Claude')
        self.assertEqual(self.patient1.telephone, '0123456790')
    
    def test_delete_patient(self):
        """Test de suppression d'un patient"""
        response = self.client.delete(self.patient_detail_url)
        
        self.assertEqual(response.status_code, status.HTTP_204_NO_CONTENT)
        self.assertEqual(Patient.objects.count(), 1)
    
    def test_search_patients(self):
        """Test de recherche de patients"""
        # Recherche par nom
        response = self.client.get(f'{self.patients_url}?search=Dupont')
        self.assertEqual(response.data['count'], 1)
        self.assertEqual(response.data['results'][0]['nom'], 'Dupont')
        
        # Recherche par prénom
        response = self.client.get(f'{self.patients_url}?search=Marie')
        self.assertEqual(response.data['count'], 1)
        self.assertEqual(response.data['results'][0]['prenom'], 'Marie')
    
    def test_filter_patients_by_gender(self):
        """Test de filtrage par sexe"""
        response = self.client.get(f'{self.patients_url}?sexe=M')
        self.assertEqual(response.data['count'], 1)
        self.assertEqual(response.data['results'][0]['sexe'], 'M')
    
    def test_patient_stats(self):
        """Test des statistiques des patients"""
        response = self.client.get(f'{self.patients_url}stats/')
        
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data['total'], 2)
        self.assertEqual(response.data['by_gender']['M'], 1)
        self.assertEqual(response.data['by_gender']['F'], 1)
    
    def test_add_note_to_patient(self):
        """Test d'ajout de note médicale"""
        data = {'note': 'Patient allergique aux antibiotiques'}
        response = self.client.post(f'{self.patient_detail_url}add_note/', data, format='json')
        
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        
        # Vérifier que la note a été ajoutée
        self.patient1.refresh_from_db()
        self.assertIn('Patient allergique aux antibiotiques', self.patient1.notes_medicales)
    
    def test_unauthorized_access(self):
        """Test d'accès non autorisé"""
        # Supprimer les credentials
        self.client.credentials()
        
        response = self.client.get(self.patients_url)
        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)
    
    def test_access_other_user_patients(self):
        """Test d'accès aux patients d'un autre utilisateur"""
        # Créer un autre utilisateur
        other_user = User.objects.create_user(
            username='otheruser',
            password='otherpass123'
        )
        
        # Créer un patient pour cet autre utilisateur
        other_patient = Patient.objects.create(
            nom='Autre',
            prenom='Patient',
            date_naissance=date(1975, 1, 1),
            sexe='M',
            telephone='0555666777',
            created_by=other_user
        )
        
        # Essayer d'accéder au patient de l'autre utilisateur
        response = self.client.get(f'/api/v1/patients/{other_patient.id}/')
        self.assertEqual(response.status_code, status.HTTP_404_NOT_FOUND)
    
    def test_invalid_patient_data(self):
        """Test avec des données invalides"""
        # Données manquantes
        data = {
            'prenom': 'Test'
            # nom manquant
        }
        
        response = self.client.post(self.patients_url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        
        # Email invalide
        data = {
            'nom': 'Test',
            'prenom': 'Patient',
            'date_naissance': '1990-01-01',
            'sexe': 'M',
            'telephone': '0123456789',
            'email': 'email_invalide'
        }
        
        response = self.client.post(self.patients_url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
    
    def test_duplicate_email(self):
        """Test avec email en double"""
        data = {
            'nom': 'Nouveau',
            'prenom': 'Patient',
            'date_naissance': '1990-01-01',
            'sexe': 'M',
            'telephone': '0123456789',
            'email': 'jean.dupont@email.com'  # Email déjà utilisé
        }
        
        response = self.client.post(self.patients_url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
    
    def test_patient_age_calculation(self):
        """Test du calcul de l'âge"""
        response = self.client.get(self.patient_detail_url)
        
        # Calculer l'âge attendu
        today = date.today()
        expected_age = today.year - self.patient1.date_naissance.year
        if today.month < self.patient1.date_naissance.month or \
           (today.month == self.patient1.date_naissance.month and today.day < self.patient1.date_naissance.day):
            expected_age -= 1
        
        self.assertEqual(response.data['age'], expected_age)
