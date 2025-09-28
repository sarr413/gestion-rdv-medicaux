from rest_framework import viewsets, status, filters
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from django_filters.rest_framework import DjangoFilterBackend
from django.db.models import Q, Count
from django.utils import timezone
from datetime import datetime, timedelta, date
from .models import RendezVous
from .serializers import (
    RendezVousSerializer, RendezVousListSerializer, RendezVousCreateSerializer,
    RendezVousUpdateStatusSerializer, RendezVousStatsSerializer
)
from api.permissions import IsPatientOwner
from api.filters import RendezVousFilter
from api.pagination import StandardResultsSetPagination


class RendezVousViewSet(viewsets.ModelViewSet):
    """
    ViewSet pour la gestion des rendez-vous
    
    Endpoints disponibles:
    - GET /api/appointments/ : Liste des rendez-vous
    - POST /api/appointments/ : Créer un rendez-vous
    - GET /api/appointments/{id}/ : Détails d'un rendez-vous
    - PUT /api/appointments/{id}/ : Modifier un rendez-vous
    - PATCH /api/appointments/{id}/ : Modification partielle
    - DELETE /api/appointments/{id}/ : Supprimer un rendez-vous
    """
    
    queryset = RendezVous.objects.all().select_related('patient').order_by('-date_rdv', '-heure_rdv')
    permission_classes = [IsAuthenticated, IsPatientOwner]
    filter_backends = [DjangoFilterBackend, filters.SearchFilter, filters.OrderingFilter]
    filterset_class = RendezVousFilter
    search_fields = ['patient__nom', 'patient__prenom', 'motif', 'notes']
    ordering_fields = ['date_rdv', 'heure_rdv', 'created_at']
    ordering = ['-date_rdv', '-heure_rdv']
    pagination_class = StandardResultsSetPagination
    
    def get_serializer_class(self):
        """Retourne le serializer approprié selon l'action"""
        if self.action == 'list':
            return RendezVousListSerializer
        elif self.action == 'create':
            return RendezVousCreateSerializer
        elif self.action == 'update_status':
            return RendezVousUpdateStatusSerializer
        return RendezVousSerializer
    
    def get_queryset(self):
        """Filtre les rendez-vous selon l'utilisateur connecté"""
        return RendezVous.objects.filter(
            patient__created_by=self.request.user
        ).select_related('patient').order_by('-date_rdv', '-heure_rdv')
    
    @action(detail=False, methods=['get'])
    def today(self, request):
        """Rendez-vous d'aujourd'hui"""
        today = timezone.now().date()
        queryset = self.get_queryset().filter(date_rdv=today)
        serializer = RendezVousListSerializer(queryset, many=True)
        return Response(serializer.data)
    
    @action(detail=False, methods=['get'])
    def upcoming(self, request):
        """Rendez-vous à venir (7 prochains jours)"""
        today = timezone.now().date()
        next_week = today + timedelta(days=7)
        
        queryset = self.get_queryset().filter(
            date_rdv__gte=today,
            date_rdv__lte=next_week,
            status__in=['planifie', 'confirme']
        )
        
        serializer = RendezVousListSerializer(queryset, many=True)
        return Response(serializer.data)
    
    @action(detail=False, methods=['get'])
    def calendar(self, request):
        """Données pour le calendrier"""
        # Paramètres de date
        year = int(request.query_params.get('year', timezone.now().year))
        month = int(request.query_params.get('month', timezone.now().month))
        
        # Filtrer par mois
        queryset = self.get_queryset().filter(
            date_rdv__year=year,
            date_rdv__month=month
        )
        
        # Grouper par date
        calendar_data = {}
        for rdv in queryset:
            date_str = rdv.date_rdv.strftime('%Y-%m-%d')
            if date_str not in calendar_data:
                calendar_data[date_str] = []
            
            calendar_data[date_str].append({
                'id': rdv.id,
                'time': rdv.heure_rdv.strftime('%H:%M'),
                'patient': rdv.patient.full_name,
                'type': rdv.type_rdv,
                'status': rdv.status,
                'motif': rdv.motif
            })
        
        return Response(calendar_data)
    
    @action(detail=True, methods=['patch'])
    def update_status(self, request, pk=None):
        """Mettre à jour uniquement le statut d'un rendez-vous"""
        appointment = self.get_object()
        serializer = RendezVousUpdateStatusSerializer(
            appointment, data=request.data, partial=True
        )
        
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
    
    @action(detail=False, methods=['get'])
    def stats(self, request):
        """Statistiques des rendez-vous"""
        queryset = self.get_queryset()
        today = timezone.now().date()
        
        # Statistiques de base
        total = queryset.count()
        today_count = queryset.filter(date_rdv=today).count()
        
        # Cette semaine
        week_start = today - timedelta(days=today.weekday())
        week_end = week_start + timedelta(days=6)
        this_week = queryset.filter(date_rdv__range=[week_start, week_end]).count()
        
        # Ce mois
        this_month = queryset.filter(
            date_rdv__year=today.year,
            date_rdv__month=today.month
        ).count()
        
        # Par statut
        by_status = {}
        for status_choice in RendezVous.STATUS_CHOICES:
            status_key = status_choice[0]
            by_status[status_key] = queryset.filter(status=status_key).count()
        
        # Par type
        by_type = {}
        for type_choice in RendezVous.TYPE_CHOICES:
            type_key = type_choice[0]
            by_type[type_key] = queryset.filter(type_rdv=type_key).count()
        
        # Rendez-vous à venir
        upcoming = queryset.filter(
            date_rdv__gte=today,
            status__in=['planifie', 'confirme']
        ).count()
        
        stats_data = {
            'total': total,
            'today': today_count,
            'this_week': this_week,
            'this_month': this_month,
            'by_status': by_status,
            'by_type': by_type,
            'upcoming': upcoming
        }
        
        serializer = RendezVousStatsSerializer(stats_data)
        return Response(serializer.data)
    
    @action(detail=False, methods=['get'])
    def conflicts(self, request):
        """Vérifier les conflits d'horaires pour une date donnée"""
        date_str = request.query_params.get('date')
        if not date_str:
            return Response(
                {'error': 'Le paramètre date est requis (format: YYYY-MM-DD)'}, 
                status=status.HTTP_400_BAD_REQUEST
            )
        
        try:
            target_date = datetime.strptime(date_str, '%Y-%m-%d').date()
        except ValueError:
            return Response(
                {'error': 'Format de date invalide (utilisez YYYY-MM-DD)'}, 
                status=status.HTTP_400_BAD_REQUEST
            )
        
        # Récupérer tous les RDV de la date
        appointments = self.get_queryset().filter(
            date_rdv=target_date,
            status__in=['planifie', 'confirme']
        ).order_by('heure_rdv')
        
        conflicts = []
        for i, rdv1 in enumerate(appointments):
            for rdv2 in appointments[i+1:]:
                # Calculer les heures de fin
                rdv1_end = datetime.combine(target_date, rdv1.heure_rdv) + timedelta(minutes=rdv1.duree or 30)
                rdv2_start = datetime.combine(target_date, rdv2.heure_rdv)
                
                # Vérifier le chevauchement
                if rdv1_end > rdv2_start:
                    conflicts.append({
                        'appointment1': {
                            'id': rdv1.id,
                            'patient': rdv1.patient.full_name,
                            'time': rdv1.heure_rdv.strftime('%H:%M'),
                            'duration': rdv1.duree
                        },
                        'appointment2': {
                            'id': rdv2.id,
                            'patient': rdv2.patient.full_name,
                            'time': rdv2.heure_rdv.strftime('%H:%M'),
                            'duration': rdv2.duree
                        }
                    })
        
        return Response({
            'date': date_str,
            'total_appointments': len(appointments),
            'conflicts': conflicts
        })
    
    @action(detail=False, methods=['post'])
    def quick_create(self, request):
        """Création rapide d'un rendez-vous avec validation des conflits"""
        serializer = RendezVousCreateSerializer(data=request.data)
        
        if serializer.is_valid():
            # Vérification supplémentaire des conflits
            patient = serializer.validated_data['patient']
            date_rdv = serializer.validated_data['date_rdv']
            heure_rdv = serializer.validated_data['heure_rdv']
            
            # Vérifier si le patient a déjà un RDV ce jour-là
            existing = self.get_queryset().filter(
                patient=patient,
                date_rdv=date_rdv,
                status__in=['planifie', 'confirme']
            ).exists()
            
            if existing:
                return Response(
                    {'error': 'Ce patient a déjà un rendez-vous prévu ce jour-là'}, 
                    status=status.HTTP_400_BAD_REQUEST
                )
            
            serializer.save()
            return Response(serializer.data, status=status.HTTP_201_CREATED)
        
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
