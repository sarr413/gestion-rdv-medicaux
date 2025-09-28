# 📚 Documentation API - Gestion Rendez-vous Médicaux

## 🚀 Vue d'ensemble

Cette API REST permet de gérer une application de rendez-vous médicaux avec les fonctionnalités suivantes :
- **Authentification** par token
- **Gestion des patients** (CRUD complet)
- **Gestion des rendez-vous** (planification, modification, statistiques)
- **Profil utilisateur** et statistiques
- **Recherche avancée** et filtres
- **Documentation interactive** avec Swagger

## 🔗 URLs principales

- **Documentation Swagger** : `http://127.0.0.1:8000/api/v1/`
- **Documentation ReDoc** : `http://127.0.0.1:8000/api/v1/redoc/`
- **API Base URL** : `http://127.0.0.1:8000/api/v1/`

## 🔐 Authentification

### Obtenir un token
```bash
POST /api/v1/auth/login/
Content-Type: application/json

{
    "username": "admin",
    "password": "admin1234"
}
```

**Réponse :**
```json
{
    "token": "9944b09199c62bcf9418ad846dd0e4bbdfc6ee4b",
    "user": {
        "id": 1,
        "username": "admin",
        "email": "admin@example.com",
        "full_name": "Admin User"
    },
    "message": "Connexion réussie"
}
```

### Utiliser le token
Ajoutez le header suivant à toutes vos requêtes :
```
Authorization: Token 9944b09199c62bcf9418ad846dd0e4bbdfc6ee4b
```

## 👥 Gestion des Patients

### Lister les patients
```bash
GET /api/v1/patients/
Authorization: Token <votre_token>
```

**Paramètres de filtrage :**
- `search` : Recherche par nom, prénom, téléphone, email
- `sexe` : M ou F
- `profession` : Filtrer par profession
- `age_min` / `age_max` : Filtrer par âge
- `has_appointments` : true/false
- `ordering` : nom, prenom, date_naissance, created_at

**Exemple :**
```bash
GET /api/v1/patients/?search=martin&age_min=18&age_max=65&ordering=-created_at
```

### Créer un patient
```bash
POST /api/v1/patients/
Authorization: Token <votre_token>
Content-Type: application/json

{
    "nom": "Martin",
    "prenom": "Jean",
    "date_naissance": "1985-03-15",
    "sexe": "M",
    "telephone": "0123456789",
    "email": "jean.martin@email.com",
    "adresse": "123 Rue de la Paix, 75001 Paris",
    "profession": "Ingénieur"
}
```

### Détails d'un patient
```bash
GET /api/v1/patients/1/
Authorization: Token <votre_token>
```

### Modifier un patient
```bash
PUT /api/v1/patients/1/
Authorization: Token <votre_token>
Content-Type: application/json

{
    "nom": "Martin",
    "prenom": "Jean-Claude",
    "telephone": "0123456790"
}
```

### Actions spéciales

#### Recherche avancée
```bash
GET /api/v1/patients/search/?q=martin&age_min=30&has_appointments=true
```

#### Rendez-vous d'un patient
```bash
GET /api/v1/patients/1/appointments/
```

#### Statistiques des patients
```bash
GET /api/v1/patients/stats/
```

#### Ajouter une note médicale
```bash
POST /api/v1/patients/1/add_note/
Content-Type: application/json

{
    "note": "Patient allergique à la pénicilline"
}
```

## 📅 Gestion des Rendez-vous

### Lister les rendez-vous
```bash
GET /api/v1/appointments/
Authorization: Token <votre_token>
```

**Paramètres de filtrage :**
- `search` : Recherche par nom patient, motif, notes
- `status` : planifie, confirme, en_cours, termine, annule
- `type_rdv` : consultation, controle, urgence, suivi
- `patient` : ID du patient
- `date_from` / `date_to` : Plage de dates
- `today` : true (rendez-vous d'aujourd'hui)
- `upcoming` : true (rendez-vous à venir)

### Créer un rendez-vous
```bash
POST /api/v1/appointments/
Authorization: Token <votre_token>
Content-Type: application/json

{
    "patient": 1,
    "date_rdv": "2024-01-15",
    "heure_rdv": "14:30:00",
    "duree": 30,
    "type_rdv": "consultation",
    "motif": "Consultation de routine",
    "notes": "Premier rendez-vous"
}
```

### Actions spéciales

#### Rendez-vous d'aujourd'hui
```bash
GET /api/v1/appointments/today/
```

#### Rendez-vous à venir (7 jours)
```bash
GET /api/v1/appointments/upcoming/
```

#### Données pour calendrier
```bash
GET /api/v1/appointments/calendar/?year=2024&month=1
```

#### Changer le statut
```bash
PATCH /api/v1/appointments/1/update_status/
Content-Type: application/json

{
    "status": "confirme"
}
```

#### Vérifier les conflits
```bash
GET /api/v1/appointments/conflicts/?date=2024-01-15
```

#### Création rapide
```bash
POST /api/v1/appointments/quick_create/
Content-Type: application/json

{
    "patient": 1,
    "date_rdv": "2024-01-15",
    "heure_rdv": "14:30:00",
    "motif": "Consultation rapide"
}
```

#### Statistiques des rendez-vous
```bash
GET /api/v1/appointments/stats/
```

## 👤 Gestion du Profil Utilisateur

### Informations utilisateur
```bash
GET /api/v1/auth/me/
Authorization: Token <votre_token>
```

### Profil complet
```bash
GET /api/v1/users/profile/
Authorization: Token <votre_token>
```

### Modifier le profil
```bash
PUT /api/v1/users/profile/
Authorization: Token <votre_token>
Content-Type: application/json

{
    "first_name": "Jean",
    "last_name": "Dupont",
    "email": "jean.dupont@email.com",
    "profile": {
        "phone": "0123456789",
        "specialite": "Médecine générale",
        "adresse": "Cabinet médical, 123 Rue de la Santé"
    }
}
```

### Changer le mot de passe
```bash
POST /api/v1/users/change_password/
Authorization: Token <votre_token>
Content-Type: application/json

{
    "old_password": "ancien_mot_de_passe",
    "new_password": "nouveau_mot_de_passe",
    "confirm_password": "nouveau_mot_de_passe"
}
```

### Statistiques utilisateur
```bash
GET /api/v1/users/stats/
Authorization: Token <votre_token>
```

### Tableau de bord
```bash
GET /api/v1/users/dashboard/
Authorization: Token <votre_token>
```

## 📊 Réponses et Formats

### Format de réponse standard
```json
{
    "count": 25,
    "total_pages": 3,
    "current_page": 1,
    "page_size": 20,
    "next": "http://127.0.0.1:8000/api/v1/patients/?page=2",
    "previous": null,
    "results": [...]
}
```

### Format d'erreur
```json
{
    "error": true,
    "message": "Données invalides",
    "status_code": 400,
    "details": {
        "nom": ["Ce champ est obligatoire."],
        "email": ["Saisissez une adresse de courriel valide."]
    }
}
```

### Formats de date
- **Date** : `YYYY-MM-DD` (ex: 2024-01-15)
- **Heure** : `HH:MM:SS` (ex: 14:30:00)
- **DateTime** : `DD/MM/YYYY HH:MM` (ex: 15/01/2024 14:30)

## 🔍 Exemples d'utilisation

### JavaScript (Fetch API)
```javascript
// Connexion
const login = async () => {
    const response = await fetch('http://127.0.0.1:8000/api/v1/auth/login/', {
        method: 'POST',
        headers: {
            'Content-Type': 'application/json',
        },
        body: JSON.stringify({
            username: 'admin',
            password: 'admin1234'
        })
    });
    
    const data = await response.json();
    localStorage.setItem('token', data.token);
    return data;
};

// Récupérer les patients
const getPatients = async () => {
    const token = localStorage.getItem('token');
    const response = await fetch('http://127.0.0.1:8000/api/v1/patients/', {
        headers: {
            'Authorization': `Token ${token}`,
        }
    });
    
    return await response.json();
};

// Créer un patient
const createPatient = async (patientData) => {
    const token = localStorage.getItem('token');
    const response = await fetch('http://127.0.0.1:8000/api/v1/patients/', {
        method: 'POST',
        headers: {
            'Authorization': `Token ${token}`,
            'Content-Type': 'application/json',
        },
        body: JSON.stringify(patientData)
    });
    
    return await response.json();
};
```

### Python (requests)
```python
import requests

# Configuration
BASE_URL = 'http://127.0.0.1:8000/api/v1'
token = None

# Connexion
def login(username, password):
    global token
    response = requests.post(f'{BASE_URL}/auth/login/', json={
        'username': username,
        'password': password
    })
    data = response.json()
    token = data['token']
    return data

# Headers avec token
def get_headers():
    return {'Authorization': f'Token {token}'}

# Récupérer les patients
def get_patients():
    response = requests.get(f'{BASE_URL}/patients/', headers=get_headers())
    return response.json()

# Créer un rendez-vous
def create_appointment(appointment_data):
    response = requests.post(
        f'{BASE_URL}/appointments/',
        json=appointment_data,
        headers=get_headers()
    )
    return response.json()
```

## 🚨 Codes d'erreur

- **200** : Succès
- **201** : Créé avec succès
- **400** : Données invalides
- **401** : Authentification requise
- **403** : Accès interdit
- **404** : Ressource non trouvée
- **409** : Conflit (ex: horaire déjà pris)
- **429** : Trop de requêtes
- **500** : Erreur serveur

## 🔧 Développement

### Installation des dépendances
```bash
pip install djangorestframework
pip install django-filter
pip install drf-yasg
pip install django-cors-headers
```

### Tests de l'API
```bash
# Lancer les tests
python manage.py test

# Tester un endpoint spécifique
curl -H "Authorization: Token <token>" http://127.0.0.1:8000/api/v1/patients/
```

## 📞 Support

Pour toute question ou problème avec l'API, consultez :
- La documentation Swagger : `http://127.0.0.1:8000/api/v1/`
- Les logs de l'application
- Le code source dans le dossier `api/`
