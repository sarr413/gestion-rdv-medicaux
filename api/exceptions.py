from rest_framework.views import exception_handler
from rest_framework.response import Response
from rest_framework import status
from django.http import Http404
from django.core.exceptions import PermissionDenied, ValidationError
import logging

logger = logging.getLogger(__name__)


def custom_exception_handler(exc, context):
    """
    Gestionnaire d'exceptions personnalisé pour l'API
    """
    # Appeler le gestionnaire par défaut de DRF
    response = exception_handler(exc, context)
    
    # Si DRF n'a pas géré l'exception, on la gère nous-mêmes
    if response is None:
        custom_response_data = {
            'error': True,
            'message': 'Une erreur inattendue s\'est produite',
            'details': str(exc),
            'status_code': status.HTTP_500_INTERNAL_SERVER_ERROR
        }
        
        # Gestion spécifique selon le type d'exception
        if isinstance(exc, Http404):
            custom_response_data['message'] = 'Ressource non trouvée'
            custom_response_data['status_code'] = status.HTTP_404_NOT_FOUND
            response = Response(custom_response_data, status=status.HTTP_404_NOT_FOUND)
            
        elif isinstance(exc, PermissionDenied):
            custom_response_data['message'] = 'Permission refusée'
            custom_response_data['status_code'] = status.HTTP_403_FORBIDDEN
            response = Response(custom_response_data, status=status.HTTP_403_FORBIDDEN)
            
        elif isinstance(exc, ValidationError):
            custom_response_data['message'] = 'Erreur de validation'
            custom_response_data['details'] = exc.message_dict if hasattr(exc, 'message_dict') else str(exc)
            custom_response_data['status_code'] = status.HTTP_400_BAD_REQUEST
            response = Response(custom_response_data, status=status.HTTP_400_BAD_REQUEST)
            
        else:
            # Log l'erreur pour le débogage
            logger.error(f"Erreur API non gérée: {exc}", exc_info=True)
            response = Response(custom_response_data, status=status.HTTP_500_INTERNAL_SERVER_ERROR)
    
    else:
        # Personnaliser la réponse DRF existante
        custom_response_data = {
            'error': True,
            'message': 'Erreur de validation',
            'status_code': response.status_code,
            'details': response.data
        }
        
        # Messages personnalisés selon le code de statut
        if response.status_code == status.HTTP_400_BAD_REQUEST:
            custom_response_data['message'] = 'Données invalides'
        elif response.status_code == status.HTTP_401_UNAUTHORIZED:
            custom_response_data['message'] = 'Authentification requise'
        elif response.status_code == status.HTTP_403_FORBIDDEN:
            custom_response_data['message'] = 'Accès interdit'
        elif response.status_code == status.HTTP_404_NOT_FOUND:
            custom_response_data['message'] = 'Ressource non trouvée'
        elif response.status_code == status.HTTP_405_METHOD_NOT_ALLOWED:
            custom_response_data['message'] = 'Méthode non autorisée'
        elif response.status_code == status.HTTP_429_TOO_MANY_REQUESTS:
            custom_response_data['message'] = 'Trop de requêtes'
        elif response.status_code >= 500:
            custom_response_data['message'] = 'Erreur serveur interne'
        
        response.data = custom_response_data
    
    return response


class APIException(Exception):
    """Exception personnalisée pour l'API"""
    
    def __init__(self, message, status_code=status.HTTP_400_BAD_REQUEST, details=None):
        self.message = message
        self.status_code = status_code
        self.details = details
        super().__init__(self.message)


class PatientNotFoundException(APIException):
    """Exception pour patient non trouvé"""
    
    def __init__(self, patient_id=None):
        message = f"Patient avec l'ID {patient_id} non trouvé" if patient_id else "Patient non trouvé"
        super().__init__(message, status.HTTP_404_NOT_FOUND)


class AppointmentConflictException(APIException):
    """Exception pour conflit de rendez-vous"""
    
    def __init__(self, message="Conflit d'horaire détecté"):
        super().__init__(message, status.HTTP_409_CONFLICT)


class InvalidDateException(APIException):
    """Exception pour date invalide"""
    
    def __init__(self, message="Date invalide"):
        super().__init__(message, status.HTTP_400_BAD_REQUEST)


class UnauthorizedAccessException(APIException):
    """Exception pour accès non autorisé"""
    
    def __init__(self, message="Accès non autorisé à cette ressource"):
        super().__init__(message, status.HTTP_403_FORBIDDEN)
