from rest_framework import viewsets, status, filters
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from django_filters.rest_framework import DjangoFilterBackend
from django.db.models import Q, Count
from django.utils import timezone
from datetime import timedelta
from .models import Patient
from .serializers import (
    PatientSerializer, PatientListSerializer, PatientCreateSerializer
)
from api.permissions import IsPatientOwner
from api.filters import PatientFilter
from api.pagination import StandardResultsSetPagination


class PatientViewSet(viewsets.ModelViewSet):
    """
    ViewSet pour la gestion des patients
    
    Endpoints disponibles:
    - GET /api/patients/ : Liste des patients
    - POST /api/patients/ : Créer un patient
    - GET /api/patients/{id}/ : Détails d'un patient
    - PUT /api/patients/{id}/ : Modifier un patient
    - PATCH /api/patients/{id}/ : Modification partielle
    - DELETE /api/patients/{id}/ : Supprimer un patient
    """
    
    queryset = Patient.objects.all().order_by('-created_at')
    permission_classes = [IsAuthenticated, IsPatientOwner]
    filter_backends = [DjangoFilterBackend, filters.SearchFilter, filters.OrderingFilter]
    filterset_class = PatientFilter
    search_fields = ['nom', 'prenom', 'telephone', 'email']
    ordering_fields = ['nom', 'prenom', 'date_naissance', 'created_at']
    ordering = ['-created_at']
    pagination_class = StandardResultsSetPagination
    
    def get_serializer_class(self):
        """Retourne le serializer approprié selon l'action"""
        if self.action == 'list':
            return PatientListSerializer
        elif self.action == 'create':
            return PatientCreateSerializer
        return PatientSerializer
    
    def get_queryset(self):
        """Filtre les patients selon l'utilisateur connecté"""
        return Patient.objects.filter(created_by=self.request.user).order_by('-created_at')
    
    def perform_create(self, serializer):
        """Associe le patient à l'utilisateur connecté lors de la création"""
        serializer.save(created_by=self.request.user)
    
    @action(detail=False, methods=['get'])
    def search(self, request):
        """
        Recherche avancée de patients
        
        Paramètres:
        - q: terme de recherche
        - age_min, age_max: filtres d'âge
        - has_appointments: patients avec/sans RDV
        """
        queryset = self.get_queryset()
        
        # Recherche textuelle
        query = request.query_params.get('q', '')
        if query:
            queryset = queryset.filter(
                Q(nom__icontains=query) |
                Q(prenom__icontains=query) |
                Q(telephone__icontains=query) |
                Q(email__icontains=query)
            )
        
        # Filtre par âge
        age_min = request.query_params.get('age_min')
        age_max = request.query_params.get('age_max')
        if age_min or age_max:
            from datetime import date, timedelta
            today = date.today()
            
            if age_max:
                date_min = today - timedelta(days=int(age_max) * 365)
                queryset = queryset.filter(date_naissance__gte=date_min)
            
            if age_min:
                date_max = today - timedelta(days=int(age_min) * 365)
                queryset = queryset.filter(date_naissance__lte=date_max)
        
        # Filtre par présence de RDV
        has_appointments = request.query_params.get('has_appointments')
        if has_appointments is not None:
            if has_appointments.lower() == 'true':
                queryset = queryset.filter(rendez_vous__isnull=False).distinct()
            else:
                queryset = queryset.filter(rendez_vous__isnull=True)
        
        serializer = PatientListSerializer(queryset, many=True)
        return Response(serializer.data)
    
    @action(detail=True, methods=['get'])
    def appointments(self, request, pk=None):
        """Retourne tous les rendez-vous d'un patient"""
        patient = self.get_object()
        appointments = patient.rendez_vous.all().order_by('-date_rdv', '-heure_rdv')
        
        from appointments.serializers import RendezVousListSerializer
        serializer = RendezVousListSerializer(appointments, many=True)
        return Response(serializer.data)
    
    @action(detail=False, methods=['get'])
    def stats(self, request):
        """Statistiques des patients"""
        queryset = self.get_queryset()
        
        stats = {
            'total': queryset.count(),
            'by_gender': {
                'M': queryset.filter(sexe='M').count(),
                'F': queryset.filter(sexe='F').count(),
            },
            'with_appointments': queryset.filter(rendez_vous__isnull=False).distinct().count(),
            'without_appointments': queryset.filter(rendez_vous__isnull=True).count(),
            'recent': queryset.filter(created_at__gte=timezone.now() - timedelta(days=30)).count(),
        }
        
        # Répartition par âge
        from datetime import date, timedelta
        today = date.today()
        stats['by_age'] = {
            '0-18': queryset.filter(date_naissance__gte=today - timedelta(days=18*365)).count(),
            '19-35': queryset.filter(
                date_naissance__gte=today - timedelta(days=35*365),
                date_naissance__lt=today - timedelta(days=18*365)
            ).count(),
            '36-60': queryset.filter(
                date_naissance__gte=today - timedelta(days=60*365),
                date_naissance__lt=today - timedelta(days=35*365)
            ).count(),
            '60+': queryset.filter(date_naissance__lt=today - timedelta(days=60*365)).count(),
        }
        
        return Response(stats)
    
    @action(detail=True, methods=['post'])
    def add_note(self, request, pk=None):
        """Ajouter une note médicale à un patient"""
        patient = self.get_object()
        note = request.data.get('note', '')
        
        if not note:
            return Response(
                {'error': 'La note ne peut pas être vide'}, 
                status=status.HTTP_400_BAD_REQUEST
            )
        
        # Ajouter la note aux notes existantes
        if patient.notes_medicales:
            patient.notes_medicales += f"\n\n[{timezone.now().strftime('%d/%m/%Y %H:%M')}] {note}"
        else:
            patient.notes_medicales = f"[{timezone.now().strftime('%d/%m/%Y %H:%M')}] {note}"
        
        patient.save()
        
        serializer = self.get_serializer(patient)
        return Response(serializer.data)
