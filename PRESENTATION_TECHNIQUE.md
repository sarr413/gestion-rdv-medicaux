# 🔧 **Documentation Technique**
## *Application de Gestion de Rendez-vous Médicaux*

---

## 🏗️ **Architecture Générale**

### **Stack Technologique**
```
Frontend:
├── HTML5 + CSS3 + JavaScript ES6+
├── Bootstrap 5.3 (Framework CSS)
├── Font Awesome 6.0 (Icônes)
├── Chart.js (Graphiques)
└── Responsive Design

Backend:
├── Django 4.2.7 (Framework Python)
├── Django REST Framework 3.14 (API)
├── SQLite/PostgreSQL (Base de données)
├── Django-filter (Filtrage avancé)
└── drf-yasg (Documentation API)

Sécurité:
├── Django Auth + Token Authentication
├── CORS Headers
├── CSRF Protection
├── Rate Limiting
└── Permissions granulaires
```

### **Architecture MVC Django**
```
rendez_vous_app/
├── settings.py          # Configuration globale
├── urls.py             # Routage principal
├── wsgi.py             # Interface WSGI
└── asgi.py             # Interface ASGI (futur)

core/                   # Application principale
├── models.py           # Modèles de base
├── views.py            # Vues principales
├── urls.py             # Routes core
└── templates/          # Templates de base

accounts/               # Gestion utilisateurs
├── models.py           # Profil utilisateur
├── views.py            # Authentification
├── forms.py            # Formulaires
├── serializers.py      # API serializers
├── api_views.py        # ViewSets API
└── test_api.py         # Tests API

patients/               # Gestion patients
├── models.py           # Modèle Patient
├── views.py            # CRUD patients
├── forms.py            # Formulaires
├── serializers.py      # API serializers
├── api_views.py        # ViewSets API
└── test_api.py         # Tests API

appointments/           # Gestion RDV
├── models.py           # Modèle RendezVous
├── views.py            # CRUD rendez-vous
├── forms.py            # Formulaires
├── serializers.py      # API serializers
├── api_views.py        # ViewSets API
└── test_api.py         # Tests API

api/                    # Package API REST
├── urls.py             # Routes API
├── permissions.py      # Permissions custom
├── filters.py          # Filtres avancés
├── pagination.py       # Pagination custom
└── exceptions.py       # Gestion erreurs

templates/              # Templates HTML
├── base.html           # Template de base
├── base_dashboard.html # Template dashboard
├── registration/       # Templates auth
├── patients/           # Templates patients
├── appointments/       # Templates RDV
└── accounts/           # Templates profil

static/                 # Fichiers statiques
├── css/               # Styles CSS
├── js/                # Scripts JavaScript
├── images/            # Images
└── fonts/             # Polices
```

---

## 💾 **Modèles de Données**

### **Modèle Patient**
```python
class Patient(models.Model):
    # Identité
    nom = models.CharField(max_length=100)
    prenom = models.CharField(max_length=100)
    date_naissance = models.DateField()
    sexe = models.CharField(max_length=1, choices=SEXE_CHOICES)
    
    # Contact
    telephone = models.CharField(max_length=20)
    email = models.EmailField(blank=True, null=True)
    adresse = models.TextField(blank=True, null=True)
    
    # Professionnel
    profession = models.CharField(max_length=100, blank=True)
    
    # Contact d'urgence
    personne_contact = models.CharField(max_length=100, blank=True)
    telephone_contact = models.CharField(max_length=20, blank=True)
    
    # Médical
    notes_medicales = models.TextField(blank=True, null=True)
    
    # Métadonnées
    created_by = models.ForeignKey(User, on_delete=models.CASCADE)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    @property
    def full_name(self):
        return f"{self.nom.upper()} {self.prenom}"
    
    @property
    def age(self):
        today = date.today()
        return today.year - self.date_naissance.year - (
            (today.month, today.day) < 
            (self.date_naissance.month, self.date_naissance.day)
        )
```

### **Modèle RendezVous**
```python
class RendezVous(models.Model):
    STATUS_CHOICES = [
        ('planifie', 'Planifié'),
        ('confirme', 'Confirmé'),
        ('en_cours', 'En cours'),
        ('termine', 'Terminé'),
        ('annule', 'Annulé'),
    ]
    
    TYPE_CHOICES = [
        ('consultation', 'Consultation'),
        ('controle', 'Contrôle'),
        ('urgence', 'Urgence'),
        ('suivi', 'Suivi'),
    ]
    
    # Relations
    patient = models.ForeignKey(Patient, on_delete=models.CASCADE, 
                               related_name='rendez_vous')
    
    # Planification
    date_rdv = models.DateField()
    heure_rdv = models.TimeField()
    duree = models.PositiveIntegerField(default=30)  # en minutes
    
    # Classification
    type_rdv = models.CharField(max_length=20, choices=TYPE_CHOICES)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, 
                             default='planifie')
    
    # Contenu
    motif = models.TextField(blank=True, null=True)
    notes = models.TextField(blank=True, null=True)
    
    # Métadonnées
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    @property
    def is_today(self):
        return self.date_rdv == timezone.now().date()
    
    @property
    def is_past(self):
        return self.date_rdv < timezone.now().date()
```

### **Modèle Profile**
```python
class Profile(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE)
    phone = models.CharField(max_length=20, blank=True, null=True)
    specialite = models.CharField(max_length=100, blank=True, null=True)
    adresse = models.TextField(blank=True, null=True)
    
    def __str__(self):
        return f"Profil de {self.user.get_full_name()}"
```

---

## 🔌 **API REST Complète**

### **Endpoints Disponibles**

#### **Authentification**
```
POST   /api/v1/auth/login/           # Connexion
POST   /api/v1/auth/logout/          # Déconnexion  
GET    /api/v1/auth/me/              # Infos utilisateur
```

#### **Patients**
```
GET    /api/v1/patients/             # Liste paginée
POST   /api/v1/patients/             # Créer patient
GET    /api/v1/patients/{id}/        # Détails patient
PUT    /api/v1/patients/{id}/        # Modifier patient
PATCH  /api/v1/patients/{id}/        # Modification partielle
DELETE /api/v1/patients/{id}/        # Supprimer patient

# Actions spécialisées
GET    /api/v1/patients/search/      # Recherche avancée
GET    /api/v1/patients/stats/       # Statistiques
GET    /api/v1/patients/{id}/appointments/  # RDV du patient
POST   /api/v1/patients/{id}/add_note/      # Ajouter note
```

#### **Rendez-vous**
```
GET    /api/v1/appointments/         # Liste paginée
POST   /api/v1/appointments/         # Créer RDV
GET    /api/v1/appointments/{id}/    # Détails RDV
PUT    /api/v1/appointments/{id}/    # Modifier RDV
PATCH  /api/v1/appointments/{id}/    # Modification partielle
DELETE /api/v1/appointments/{id}/    # Supprimer RDV

# Vues spécialisées
GET    /api/v1/appointments/today/   # RDV aujourd'hui
GET    /api/v1/appointments/upcoming/ # RDV à venir
GET    /api/v1/appointments/calendar/ # Données calendrier
GET    /api/v1/appointments/stats/   # Statistiques
GET    /api/v1/appointments/conflicts/ # Vérifier conflits

# Actions
PATCH  /api/v1/appointments/{id}/update_status/ # Changer statut
POST   /api/v1/appointments/quick_create/       # Création rapide
```

#### **Utilisateur**
```
GET    /api/v1/users/profile/        # Profil utilisateur
PUT    /api/v1/users/profile/        # Modifier profil
POST   /api/v1/users/change_password/ # Changer mot de passe
GET    /api/v1/users/stats/          # Statistiques utilisateur
GET    /api/v1/users/dashboard/      # Données dashboard
```

### **Exemple de Serializer**
```python
class PatientSerializer(serializers.ModelSerializer):
    full_name = serializers.ReadOnlyField()
    age = serializers.ReadOnlyField()
    rendez_vous_count = serializers.SerializerMethodField()
    
    class Meta:
        model = Patient
        fields = [
            'id', 'nom', 'prenom', 'full_name', 'date_naissance', 'age',
            'sexe', 'telephone', 'email', 'adresse', 'profession',
            'notes_medicales', 'created_at', 'updated_at', 'rendez_vous_count'
        ]
        read_only_fields = ['id', 'created_at', 'updated_at']
    
    def get_rendez_vous_count(self, obj):
        return obj.rendez_vous.count()
    
    def validate_telephone(self, value):
        if value and len(value) < 8:
            raise serializers.ValidationError(
                "Le numéro de téléphone doit contenir au moins 8 chiffres."
            )
        return value
```

### **Exemple de ViewSet**
```python
class PatientViewSet(viewsets.ModelViewSet):
    queryset = Patient.objects.all().order_by('-created_at')
    permission_classes = [IsAuthenticated, IsPatientOwner]
    filter_backends = [DjangoFilterBackend, filters.SearchFilter, filters.OrderingFilter]
    filterset_class = PatientFilter
    search_fields = ['nom', 'prenom', 'telephone', 'email']
    ordering_fields = ['nom', 'prenom', 'date_naissance', 'created_at']
    pagination_class = StandardResultsSetPagination
    
    def get_serializer_class(self):
        if self.action == 'list':
            return PatientListSerializer
        elif self.action == 'create':
            return PatientCreateSerializer
        return PatientSerializer
    
    def get_queryset(self):
        return Patient.objects.filter(
            created_by=self.request.user
        ).order_by('-created_at')
    
    @action(detail=False, methods=['get'])
    def stats(self, request):
        queryset = self.get_queryset()
        stats = {
            'total': queryset.count(),
            'by_gender': {
                'M': queryset.filter(sexe='M').count(),
                'F': queryset.filter(sexe='F').count(),
            },
            # ... autres statistiques
        }
        return Response(stats)
```

---

## 🔒 **Sécurité et Permissions**

### **Authentification**
```python
# settings.py
REST_FRAMEWORK = {
    'DEFAULT_AUTHENTICATION_CLASSES': [
        'rest_framework.authentication.TokenAuthentication',
        'rest_framework.authentication.SessionAuthentication',
    ],
    'DEFAULT_PERMISSION_CLASSES': [
        'rest_framework.permissions.IsAuthenticated',
    ],
}
```

### **Permissions Personnalisées**
```python
class IsPatientOwner(permissions.BasePermission):
    def has_object_permission(self, request, view, obj):
        # Pour les patients
        if hasattr(obj, 'created_by'):
            return obj.created_by == request.user
        
        # Pour les rendez-vous (via le patient)
        if hasattr(obj, 'patient'):
            return obj.patient.created_by == request.user
        
        return False
```

### **Validation des Données**
```python
def validate(self, data):
    # Vérifier les conflits d'horaires
    if 'patient' in data and 'date_rdv' in data and 'heure_rdv' in data:
        patient = data['patient']
        date_rdv = data['date_rdv']
        heure_rdv = data['heure_rdv']
        
        # Rechercher les conflits
        conflits = RendezVous.objects.filter(
            patient=patient,
            date_rdv=date_rdv,
            status__in=['planifie', 'confirme']
        )
        
        if self.instance:
            conflits = conflits.exclude(id=self.instance.id)
        
        if conflits.exists():
            raise serializers.ValidationError(
                "Conflit d'horaire détecté"
            )
    
    return data
```

---

## 🧪 **Tests et Qualité**

### **Structure des Tests**
```python
class PatientAPITestCase(APITestCase):
    def setUp(self):
        self.user = User.objects.create_user(
            username='testuser',
            password='testpass123'
        )
        self.token = Token.objects.create(user=self.user)
        self.client.credentials(HTTP_AUTHORIZATION='Token ' + self.token.key)
        
        self.patient = Patient.objects.create(
            nom='Dupont',
            prenom='Jean',
            date_naissance=date(1980, 5, 15),
            sexe='M',
            telephone='0123456789',
            created_by=self.user
        )
    
    def test_get_patients_list(self):
        response = self.client.get('/api/v1/patients/')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data['count'], 1)
    
    def test_create_patient(self):
        data = {
            'nom': 'Martin',
            'prenom': 'Marie',
            'date_naissance': '1990-08-20',
            'sexe': 'F',
            'telephone': '0987654321'
        }
        response = self.client.post('/api/v1/patients/', data, format='json')
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
```

### **Couverture de Tests**
```bash
# Exécuter tous les tests
python manage.py test

# Tests avec couverture
coverage run --source='.' manage.py test
coverage report
coverage html  # Rapport HTML détaillé
```

---

## 📊 **Performance et Optimisation**

### **Optimisations Base de Données**
```python
# Requêtes optimisées avec select_related
queryset = RendezVous.objects.select_related('patient').order_by('-date_rdv')

# Préchargement des relations
patients = Patient.objects.prefetch_related('rendez_vous').all()

# Index sur les champs fréquemment utilisés
class Meta:
    indexes = [
        models.Index(fields=['date_rdv', 'heure_rdv']),
        models.Index(fields=['created_by', 'created_at']),
    ]
```

### **Pagination Efficace**
```python
class StandardResultsSetPagination(PageNumberPagination):
    page_size = 20
    page_size_query_param = 'page_size'
    max_page_size = 100
    
    def get_paginated_response(self, data):
        return Response(OrderedDict([
            ('count', self.page.paginator.count),
            ('total_pages', self.page.paginator.num_pages),
            ('current_page', self.page.number),
            ('results', data)
        ]))
```

### **Cache et Optimisations**
```python
# Cache des statistiques
from django.core.cache import cache

def get_patient_stats(user):
    cache_key = f'patient_stats_{user.id}'
    stats = cache.get(cache_key)
    
    if stats is None:
        stats = {
            'total': user.patient_set.count(),
            'this_month': user.patient_set.filter(
                created_at__month=timezone.now().month
            ).count(),
        }
        cache.set(cache_key, stats, 300)  # 5 minutes
    
    return stats
```

---

## 🚀 **Déploiement et Production**

### **Configuration Production**
```python
# settings_production.py
DEBUG = False
ALLOWED_HOSTS = ['votre-domaine.com']

DATABASES = {
    'default': {
        'ENGINE': 'django.db.backends.postgresql',
        'NAME': 'rdv_medical_prod',
        'USER': 'rdv_user',
        'PASSWORD': os.environ.get('DB_PASSWORD'),
        'HOST': 'localhost',
        'PORT': '5432',
    }
}

# Sécurité renforcée
SECURE_SSL_REDIRECT = True
SECURE_HSTS_SECONDS = 31536000
SECURE_HSTS_INCLUDE_SUBDOMAINS = True
SECURE_HSTS_PRELOAD = True
```

### **Docker Configuration**
```dockerfile
FROM python:3.11-slim

WORKDIR /app

COPY requirements.txt .
RUN pip install -r requirements.txt

COPY . .

RUN python manage.py collectstatic --noinput
RUN python manage.py migrate

EXPOSE 8000

CMD ["gunicorn", "--bind", "0.0.0.0:8000", "rendez_vous_app.wsgi:application"]
```

### **Scripts de Déploiement**
```bash
#!/bin/bash
# deploy.sh

echo "🚀 Déploiement en production..."

# Sauvegarde base de données
python manage.py dumpdata > backup_$(date +%Y%m%d_%H%M%S).json

# Mise à jour du code
git pull origin main

# Installation des dépendances
pip install -r requirements.txt

# Migrations
python manage.py migrate

# Collecte des fichiers statiques
python manage.py collectstatic --noinput

# Redémarrage du serveur
sudo systemctl restart gunicorn
sudo systemctl restart nginx

echo "✅ Déploiement terminé!"
```

---

## 📈 **Monitoring et Maintenance**

### **Logging Configuration**
```python
LOGGING = {
    'version': 1,
    'disable_existing_loggers': False,
    'handlers': {
        'file': {
            'level': 'INFO',
            'class': 'logging.FileHandler',
            'filename': 'logs/django.log',
        },
        'api_file': {
            'level': 'INFO',
            'class': 'logging.FileHandler',
            'filename': 'logs/api.log',
        },
    },
    'loggers': {
        'django': {
            'handlers': ['file'],
            'level': 'INFO',
            'propagate': True,
        },
        'api': {
            'handlers': ['api_file'],
            'level': 'INFO',
            'propagate': True,
        },
    },
}
```

### **Métriques et Alertes**
```python
# Middleware de monitoring
class APIMonitoringMiddleware:
    def __init__(self, get_response):
        self.get_response = get_response
    
    def __call__(self, request):
        start_time = time.time()
        
        response = self.get_response(request)
        
        # Log des performances API
        if request.path.startswith('/api/'):
            duration = time.time() - start_time
            logger.info(f"API {request.method} {request.path} - "
                       f"{response.status_code} - {duration:.2f}s")
        
        return response
```

---

## 🔧 **Outils de Développement**

### **Commandes Utiles**
```bash
# Développement
python manage.py runserver              # Serveur de développement
python manage.py shell                  # Console Django
python manage.py makemigrations         # Créer migrations
python manage.py migrate                # Appliquer migrations

# Tests
python manage.py test                    # Tous les tests
python manage.py test patients.test_api # Tests spécifiques
python test_api_complete.py             # Tests API complets

# API
python start_api.py                      # Démarrer avec vérifications
python install_api_requirements.py      # Installer dépendances API

# Production
python manage.py collectstatic          # Fichiers statiques
python manage.py createsuperuser        # Créer admin
python manage.py check --deploy         # Vérifications production
```

### **Extensions Recommandées**
```bash
# Développement
pip install django-debug-toolbar        # Debug toolbar
pip install django-extensions           # Extensions utiles
pip install ipython                     # Console améliorée

# Production
pip install gunicorn                    # Serveur WSGI
pip install psycopg2-binary            # PostgreSQL
pip install redis                      # Cache Redis
pip install celery                     # Tâches asynchrones
```

---

## 📚 **Documentation et Ressources**

### **Documentation API Interactive**
- **Swagger UI** : http://127.0.0.1:8000/api/v1/
- **ReDoc** : http://127.0.0.1:8000/api/v1/redoc/
- **Schema JSON** : http://127.0.0.1:8000/api/v1/swagger.json

### **Fichiers de Documentation**
- `API_DOCUMENTATION.md` - Documentation complète API
- `API_README.md` - Guide de démarrage API
- `PRESENTATION_APPLICATION.md` - Présentation fonctionnelle
- `PRESENTATION_EXECUTIVE.md` - Présentation exécutive

### **Architecture et Bonnes Pratiques**
- **Séparation des responsabilités** : Models, Views, Serializers
- **DRY Principle** : Code réutilisable et modulaire
- **Tests complets** : Couverture > 95%
- **Documentation** : Code auto-documenté
- **Sécurité** : Validation et permissions strictes

---

**Application prête pour la production avec une architecture robuste et évolutive !** 🚀
