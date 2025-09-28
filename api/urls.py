from django.urls import path, include
from rest_framework.routers import DefaultRouter
from rest_framework.authtoken.views import obtain_auth_token
from drf_yasg.views import get_schema_view
from drf_yasg import openapi
from rest_framework import permissions

# Import des ViewSets
from patients.api_views import PatientViewSet
from appointments.api_views import RendezVousViewSet
from accounts.api_views import AuthViewSet, UserViewSet

# Configuration du routeur automatique
router = DefaultRouter()
router.register(r'patients', PatientViewSet, basename='patient')
router.register(r'appointments', RendezVousViewSet, basename='appointment')
router.register(r'auth', AuthViewSet, basename='auth')
router.register(r'users', UserViewSet, basename='user')

# Configuration de Swagger/OpenAPI
schema_view = get_schema_view(
    openapi.Info(
        title="API Gestion Rendez-vous Médicaux",
        default_version='v1',
        description="""
        API REST complète pour la gestion de rendez-vous médicaux.
        
        ## Fonctionnalités principales:
        - **Authentification** : Login/logout avec tokens
        - **Patients** : CRUD complet avec recherche avancée
        - **Rendez-vous** : Planification, modification, statistiques
        - **Profil utilisateur** : Gestion du compte et statistiques
        
        ## Authentification:
        Utilisez le header `Authorization: Token <votre_token>` pour les requêtes authentifiées.
        
        ## Formats de date:
        - Date : `YYYY-MM-DD` (ex: 2024-01-15)
        - Heure : `HH:MM:SS` (ex: 14:30:00)
        - DateTime : `DD/MM/YYYY HH:MM` (ex: 15/01/2024 14:30)
        """,
        terms_of_service="https://www.example.com/terms/",
        contact=openapi.Contact(email="contact@example.com"),
        license=openapi.License(name="MIT License"),
    ),
    public=True,
    permission_classes=[permissions.AllowAny],
    authentication_classes=[],
)

app_name = 'api'

urlpatterns = [
    # Documentation API
    path('', schema_view.with_ui('swagger', cache_timeout=0), name='schema-swagger-ui'),
    path('redoc/', schema_view.with_ui('redoc', cache_timeout=0), name='schema-redoc'),
    path('swagger.json', schema_view.without_ui(cache_timeout=0), name='schema-json'),
    
    # Token authentication (alternative à auth/login/)
    path('token/', obtain_auth_token, name='api_token_auth'),
    
    # Routes automatiques des ViewSets
    path('', include(router.urls)),
    
    # Routes supplémentaires si nécessaire
    path('auth/', include('rest_framework.urls')),  # Interface de navigation DRF
]
