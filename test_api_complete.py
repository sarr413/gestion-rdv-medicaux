#!/usr/bin/env python3
"""
Script de test complet pour l'API REST
"""

import subprocess
import sys
import os
import django
from django.conf import settings

# Configuration Django
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'rendez_vous_app.settings')
django.setup()

def run_command(command, description):
    """Exécute une commande et affiche le résultat"""
    print(f"\n🔄 {description}...")
    try:
        result = subprocess.run(command, shell=True, check=True, capture_output=True, text=True)
        print(f"✅ {description} - Succès")
        if result.stdout:
            print(f"📄 Sortie: {result.stdout[:200]}...")
        return True
    except subprocess.CalledProcessError as e:
        print(f"❌ {description} - Erreur: {e}")
        if e.stderr:
            print(f"📄 Erreur: {e.stderr[:200]}...")
        return False

def test_api_endpoints():
    """Test des endpoints de l'API avec curl"""
    print("\n🧪 Test des endpoints de l'API")
    print("=" * 50)
    
    # Base URL
    base_url = "http://127.0.0.1:8000/api/v1"
    
    # Test de la documentation
    endpoints_to_test = [
        {
            "url": f"{base_url}/",
            "description": "Documentation Swagger",
            "method": "GET"
        },
        {
            "url": f"{base_url}/patients/",
            "description": "Liste des patients (sans auth)",
            "method": "GET",
            "expect_401": True
        }
    ]
    
    print("📡 Test des endpoints disponibles...")
    
    for endpoint in endpoints_to_test:
        url = endpoint["url"]
        desc = endpoint["description"]
        method = endpoint["method"]
        expect_401 = endpoint.get("expect_401", False)
        
        command = f'curl -s -o /dev/null -w "%{{http_code}}" -X {method} "{url}"'
        
        try:
            result = subprocess.run(command, shell=True, capture_output=True, text=True)
            status_code = result.stdout.strip()
            
            if expect_401 and status_code == "401":
                print(f"✅ {desc} - Code {status_code} (attendu)")
            elif not expect_401 and status_code in ["200", "301", "302"]:
                print(f"✅ {desc} - Code {status_code}")
            else:
                print(f"⚠️ {desc} - Code {status_code}")
                
        except Exception as e:
            print(f"❌ {desc} - Erreur: {e}")

def run_django_tests():
    """Exécute les tests Django"""
    print("\n🧪 Exécution des tests Django")
    print("=" * 50)
    
    # Tests par application
    test_commands = [
        ("python manage.py test patients.test_api", "Tests API Patients"),
        ("python manage.py test appointments.test_api", "Tests API Rendez-vous"),
        ("python manage.py test accounts.test_api", "Tests API Comptes"),
    ]
    
    success_count = 0
    for command, description in test_commands:
        if run_command(command, description):
            success_count += 1
    
    print(f"\n📊 Résultats des tests: {success_count}/{len(test_commands)} suites réussies")
    return success_count == len(test_commands)

def check_api_configuration():
    """Vérifie la configuration de l'API"""
    print("\n🔧 Vérification de la configuration de l'API")
    print("=" * 50)
    
    checks = []
    
    # Vérifier les apps installées
    required_apps = [
        'rest_framework',
        'rest_framework.authtoken',
        'django_filters',
        'drf_yasg',
        'corsheaders'
    ]
    
    for app in required_apps:
        if app in settings.INSTALLED_APPS:
            print(f"✅ {app} - Installé")
            checks.append(True)
        else:
            print(f"❌ {app} - Manquant")
            checks.append(False)
    
    # Vérifier la configuration REST_FRAMEWORK
    if hasattr(settings, 'REST_FRAMEWORK'):
        print("✅ Configuration REST_FRAMEWORK - Présente")
        checks.append(True)
    else:
        print("❌ Configuration REST_FRAMEWORK - Manquante")
        checks.append(False)
    
    # Vérifier CORS
    if hasattr(settings, 'CORS_ALLOWED_ORIGINS'):
        print("✅ Configuration CORS - Présente")
        checks.append(True)
    else:
        print("❌ Configuration CORS - Manquante")
        checks.append(False)
    
    success_rate = sum(checks) / len(checks) * 100
    print(f"\n📊 Configuration: {success_rate:.1f}% complète")
    
    return success_rate > 80

def create_test_data():
    """Crée des données de test"""
    print("\n📝 Création de données de test")
    print("=" * 50)
    
    try:
        from django.contrib.auth.models import User
        from rest_framework.authtoken.models import Token
        from patients.models import Patient
        from appointments.models import RendezVous
        from datetime import date, time, timedelta
        from django.utils import timezone
        
        # Créer un utilisateur de test s'il n'existe pas
        username = 'api_test_user'
        if not User.objects.filter(username=username).exists():
            user = User.objects.create_user(
                username=username,
                email='api_test@example.com',
                password='testpass123',
                first_name='API',
                last_name='Test'
            )
            print(f"✅ Utilisateur de test créé: {username}")
        else:
            user = User.objects.get(username=username)
            print(f"✅ Utilisateur de test existant: {username}")
        
        # Créer un token
        token, created = Token.objects.get_or_create(user=user)
        if created:
            print(f"✅ Token créé: {token.key[:10]}...")
        else:
            print(f"✅ Token existant: {token.key[:10]}...")
        
        # Créer des patients de test
        if not Patient.objects.filter(created_by=user).exists():
            patients_data = [
                {
                    'nom': 'Test',
                    'prenom': 'Patient1',
                    'date_naissance': date(1980, 1, 15),
                    'sexe': 'M',
                    'telephone': '0123456789',
                    'email': 'patient1@test.com'
                },
                {
                    'nom': 'Test',
                    'prenom': 'Patient2',
                    'date_naissance': date(1990, 5, 20),
                    'sexe': 'F',
                    'telephone': '0987654321',
                    'email': 'patient2@test.com'
                }
            ]
            
            for data in patients_data:
                Patient.objects.create(created_by=user, **data)
            
            print(f"✅ {len(patients_data)} patients de test créés")
        else:
            print("✅ Patients de test existants")
        
        # Créer des rendez-vous de test
        patients = Patient.objects.filter(created_by=user)
        if patients.exists() and not RendezVous.objects.filter(patient__created_by=user).exists():
            today = timezone.now().date()
            tomorrow = today + timedelta(days=1)
            
            rdv_data = [
                {
                    'patient': patients[0],
                    'date_rdv': today,
                    'heure_rdv': time(9, 0),
                    'type_rdv': 'consultation',
                    'motif': 'Test consultation'
                },
                {
                    'patient': patients[1] if len(patients) > 1 else patients[0],
                    'date_rdv': tomorrow,
                    'heure_rdv': time(14, 30),
                    'type_rdv': 'controle',
                    'motif': 'Test contrôle'
                }
            ]
            
            for data in rdv_data:
                RendezVous.objects.create(**data)
            
            print(f"✅ {len(rdv_data)} rendez-vous de test créés")
        else:
            print("✅ Rendez-vous de test existants")
        
        print(f"\n🔑 Token pour les tests: {token.key}")
        print("💡 Utilisez ce token dans vos requêtes API:")
        print(f"   Authorization: Token {token.key}")
        
        return True
        
    except Exception as e:
        print(f"❌ Erreur lors de la création des données de test: {e}")
        return False

def main():
    """Fonction principale"""
    print("🚀 Test complet de l'API REST")
    print("=" * 60)
    
    # Vérifier la configuration
    if not check_api_configuration():
        print("\n❌ Configuration incomplète. Vérifiez les settings.")
        return False
    
    # Créer des données de test
    if not create_test_data():
        print("\n❌ Impossible de créer les données de test.")
        return False
    
    # Exécuter les tests Django
    print("\n" + "=" * 60)
    if not run_django_tests():
        print("\n⚠️ Certains tests ont échoué.")
    
    # Test des endpoints (nécessite que le serveur soit lancé)
    print("\n" + "=" * 60)
    print("🌐 Pour tester les endpoints, lancez le serveur avec:")
    print("   python manage.py runserver")
    print("\nPuis accédez à:")
    print("   📚 Documentation: http://127.0.0.1:8000/api/v1/")
    print("   🔍 ReDoc: http://127.0.0.1:8000/api/v1/redoc/")
    
    print("\n" + "=" * 60)
    print("✅ Tests terminés!")
    print("\n📋 Résumé des endpoints disponibles:")
    
    endpoints = [
        "POST /api/v1/auth/login/ - Connexion",
        "POST /api/v1/auth/logout/ - Déconnexion",
        "GET /api/v1/auth/me/ - Infos utilisateur",
        "GET /api/v1/patients/ - Liste des patients",
        "POST /api/v1/patients/ - Créer un patient",
        "GET /api/v1/patients/{id}/ - Détails patient",
        "GET /api/v1/patients/stats/ - Statistiques patients",
        "GET /api/v1/appointments/ - Liste des RDV",
        "POST /api/v1/appointments/ - Créer un RDV",
        "GET /api/v1/appointments/today/ - RDV aujourd'hui",
        "GET /api/v1/appointments/stats/ - Statistiques RDV",
        "GET /api/v1/users/profile/ - Profil utilisateur",
        "GET /api/v1/users/dashboard/ - Données tableau de bord"
    ]
    
    for endpoint in endpoints:
        print(f"  📡 {endpoint}")
    
    return True

if __name__ == "__main__":
    try:
        success = main()
        sys.exit(0 if success else 1)
    except KeyboardInterrupt:
        print("\n\n⚠️ Tests interrompus par l'utilisateur")
        sys.exit(1)
    except Exception as e:
        print(f"\n❌ Erreur inattendue: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)
