from rest_framework import permissions


class IsOwnerOrReadOnly(permissions.BasePermission):
    """
    Permission personnalisée pour permettre seulement aux propriétaires
    d'un objet de le modifier.
    """
    
    def has_object_permission(self, request, view, obj):
        # Permissions de lecture pour toutes les requêtes
        if request.method in permissions.SAFE_METHODS:
            return True
        
        # Permissions d'écriture seulement pour le propriétaire
        return obj.created_by == request.user


class IsPatientOwner(permissions.BasePermission):
    """
    Permission pour vérifier que l'utilisateur est le créateur du patient
    """
    
    def has_object_permission(self, request, view, obj):
        # Pour les patients
        if hasattr(obj, 'created_by'):
            return obj.created_by == request.user
        
        # Pour les rendez-vous (vérifier via le patient)
        if hasattr(obj, 'patient'):
            return obj.patient.created_by == request.user
        
        return False


class IsAuthenticatedAndActive(permissions.BasePermission):
    """
    Permission pour vérifier que l'utilisateur est authentifié et actif
    """
    
    def has_permission(self, request, view):
        return (
            request.user and
            request.user.is_authenticated and
            request.user.is_active
        )


class IsOwnerOrStaff(permissions.BasePermission):
    """
    Permission pour les propriétaires ou le staff
    """
    
    def has_object_permission(self, request, view, obj):
        # Staff peut tout faire
        if request.user.is_staff:
            return True
        
        # Propriétaire peut modifier ses objets
        if hasattr(obj, 'created_by'):
            return obj.created_by == request.user
        
        # Pour les profils utilisateur
        if hasattr(obj, 'user'):
            return obj.user == request.user
        
        return obj == request.user
