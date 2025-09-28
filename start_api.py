#!/usr/bin/env python3
"""
Script de démarrage et vérification de l'API REST
"""

import subprocess
import sys
import os
import time
import requests
from threading import Thread
import django
from django.conf import settings

# Configuration Django
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'rendez_vous_app.settings')
django.setup()

def run_command(command, description, capture_output=True):
    """Exécute une commande et affiche le résultat"""
    print(f"🔄 {description}...")
    try:
        if capture_output:
            result = subprocess.run(command, shell=True, check=True, capture_output=True, text=True)
            print(f"✅ {description} - Succès")
            return True, result.stdout
        else:
            # Pour les commandes longues comme runserver
            process = subprocess.Popen(command, shell=True)
            return True, process
    except subprocess.CalledProcessError as e:
        print(f"❌ {description} - Erreur: {e}")
        if e.stderr:
            print(f"📄 Erreur: {e.stderr[:200]}...")
        return False, None

def check_server_status(url, max_attempts=10, delay=2):
    """Vérifie si le serveur est démarré"""
    print(f"🔍 Vérification du serveur sur {url}...")
    
    for attempt in range(max_attempts):
        try:
            response = requests.get(url, timeout=5)
            if response.status_code in [200, 301, 302]:
                print(f"✅ Serveur accessible - Code {response.status_code}")
                return True
        except requests.exceptions.RequestException:
            if attempt < max_attempts - 1:
                print(f"⏳ Tentative {attempt + 1}/{max_attempts} - Attente {delay}s...")
                time.sleep(delay)
            else:
                print(f"❌ Serveur non accessible après {max_attempts} tentatives")
    
    return False

def create_api_token():
    """Crée un token API pour les tests"""
    try:
        from django.contrib.auth.models import User
        from rest_framework.authtoken.models import Token
        
        # Utiliser l'admin existant ou en créer un
        try:
            user = User.objects.get(username='admin')
            print("✅ Utilisateur admin trouvé")
        except User.DoesNotExist:
            print("⚠️ Utilisateur admin non trouvé, création...")
            user = User.objects.create_superuser(
                username='admin',
                email='admin@example.com',
                password='admin1234'
            )
            print("✅ Utilisateur admin créé")
        
        # Créer ou récupérer le token
        token, created = Token.objects.get_or_create(user=user)
        if created:
            print(f"✅ Token API créé: {token.key[:10]}...")
        else:
            print(f"✅ Token API existant: {token.key[:10]}...")
        
        return token.key
        
    except Exception as e:
        print(f"❌ Erreur lors de la création du token: {e}")
        return None

def test_api_endpoints(token):
    """Test rapide des endpoints principaux"""
    print("\n🧪 Test des endpoints principaux")
    print("=" * 50)
    
    base_url = "http://127.0.0.1:8000/api/v1"
    headers = {'Authorization': f'Token {token}'} if token else {}
    
    endpoints = [
        {
            'url': f'{base_url}/',
            'name': 'Documentation Swagger',
            'auth_required': False
        },
        {
            'url': f'{base_url}/auth/me/',
            'name': 'Informations utilisateur',
            'auth_required': True
        },
        {
            'url': f'{base_url}/patients/',
            'name': 'Liste des patients',
            'auth_required': True
        },
        {
            'url': f'{base_url}/appointments/',
            'name': 'Liste des rendez-vous',
            'auth_required': True
        },
        {
            'url': f'{base_url}/users/dashboard/',
            'name': 'Tableau de bord',
            'auth_required': True
        }
    ]
    
    success_count = 0
    for endpoint in endpoints:
        try:
            url = endpoint['url']
            name = endpoint['name']
            auth_required = endpoint['auth_required']
            
            # Utiliser les headers avec token si nécessaire
            test_headers = headers if auth_required else {}
            
            response = requests.get(url, headers=test_headers, timeout=10)
            
            if response.status_code == 200:
                print(f"✅ {name} - OK")
                success_count += 1
            elif response.status_code == 401 and not token and auth_required:
                print(f"⚠️ {name} - Authentification requise (normal)")
                success_count += 1
            else:
                print(f"❌ {name} - Code {response.status_code}")
                
        except requests.exceptions.RequestException as e:
            print(f"❌ {name} - Erreur: {e}")
    
    print(f"\n📊 Résultats: {success_count}/{len(endpoints)} endpoints testés avec succès")
    return success_count == len(endpoints)

def display_api_info(token):
    """Affiche les informations de l'API"""
    print("\n" + "=" * 60)
    print("🎉 API REST DÉMARRÉE AVEC SUCCÈS !")
    print("=" * 60)
    
    print("\n📡 URLs principales:")
    print("   🏠 Application web: http://127.0.0.1:8000/")
    print("   📚 Documentation API: http://127.0.0.1:8000/api/v1/")
    print("   📖 ReDoc: http://127.0.0.1:8000/api/v1/redoc/")
    print("   🔧 Admin Django: http://127.0.0.1:8000/admin/")
    
    if token:
        print(f"\n🔑 Token API pour les tests:")
        print(f"   {token}")
        print("\n💡 Exemple d'utilisation:")
        print("   curl -H 'Authorization: Token " + token + "' \\")
        print("        http://127.0.0.1:8000/api/v1/patients/")
    
    print("\n📋 Endpoints disponibles:")
    endpoints = [
        "🔐 POST /api/v1/auth/login/ - Connexion",
        "👥 GET /api/v1/patients/ - Liste des patients",
        "📅 GET /api/v1/appointments/ - Liste des RDV",
        "📊 GET /api/v1/users/dashboard/ - Tableau de bord",
        "📈 GET /api/v1/patients/stats/ - Statistiques patients",
        "📊 GET /api/v1/appointments/stats/ - Statistiques RDV"
    ]
    
    for endpoint in endpoints:
        print(f"   {endpoint}")
    
    print("\n🛠️ Commandes utiles:")
    print("   python manage.py shell - Console Django")
    print("   python test_api_complete.py - Tests complets")
    print("   Ctrl+C - Arrêter le serveur")

def main():
    """Fonction principale"""
    print("🚀 DÉMARRAGE DE L'API REST")
    print("=" * 60)
    
    # Vérifications préliminaires
    print("🔧 Vérifications préliminaires...")
    
    # Vérifier que Django est configuré
    try:
        from django.core.management import execute_from_command_line
        print("✅ Django configuré correctement")
    except Exception as e:
        print(f"❌ Erreur Django: {e}")
        return False
    
    # Appliquer les migrations si nécessaire
    success, _ = run_command(
        "python manage.py migrate --check",
        "Vérification des migrations"
    )
    
    if not success:
        print("🔄 Application des migrations...")
        run_command("python manage.py migrate", "Application des migrations")
    
    # Créer un token API
    token = create_api_token()
    
    # Démarrer le serveur
    print("\n🌐 Démarrage du serveur Django...")
    print("   URL: http://127.0.0.1:8000")
    print("   Appuyez sur Ctrl+C pour arrêter")
    
    try:
        # Démarrer le serveur en arrière-plan pour les tests
        server_process = subprocess.Popen([
            sys.executable, 'manage.py', 'runserver', '127.0.0.1:8000'
        ], stdout=subprocess.PIPE, stderr=subprocess.PIPE)
        
        # Attendre que le serveur démarre
        if check_server_status("http://127.0.0.1:8000"):
            # Tester les endpoints
            test_api_endpoints(token)
            
            # Afficher les informations
            display_api_info(token)
            
            # Garder le serveur en vie
            print("\n⏳ Serveur en cours d'exécution...")
            print("   Appuyez sur Ctrl+C pour arrêter")
            
            try:
                server_process.wait()
            except KeyboardInterrupt:
                print("\n\n🛑 Arrêt du serveur...")
                server_process.terminate()
                server_process.wait()
                print("✅ Serveur arrêté proprement")
        else:
            print("❌ Impossible de démarrer le serveur")
            server_process.terminate()
            return False
            
    except KeyboardInterrupt:
        print("\n\n🛑 Arrêt demandé par l'utilisateur")
        return True
    except Exception as e:
        print(f"\n❌ Erreur lors du démarrage: {e}")
        return False
    
    return True

if __name__ == "__main__":
    try:
        success = main()
        sys.exit(0 if success else 1)
    except KeyboardInterrupt:
        print("\n\n⚠️ Démarrage interrompu par l'utilisateur")
        sys.exit(1)
    except Exception as e:
        print(f"\n❌ Erreur inattendue: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)
