from rest_framework import viewsets, status, permissions
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.authtoken.models import Token
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.models import User
from django.utils import timezone
from datetime import timedelta
from .models import Profile
from .serializers import (
    UserSerializer, UserUpdateSerializer, ChangePasswordSerializer,
    LoginSerializer, UserStatsSerializer
)


class AuthViewSet(viewsets.ViewSet):
    """
    ViewSet pour l'authentification
    
    Endpoints disponibles:
    - POST /api/auth/login/ : Connexion
    - POST /api/auth/logout/ : Déconnexion
    - GET /api/auth/me/ : Informations utilisateur actuel
    """
    
    @action(detail=False, methods=['post'], permission_classes=[permissions.AllowAny])
    def login(self, request):
        """Authentification et génération de token"""
        serializer = LoginSerializer(data=request.data)
        
        if serializer.is_valid():
            user = serializer.validated_data['user']
            
            # Créer ou récupérer le token
            token, created = Token.objects.get_or_create(user=user)
            
            # Mettre à jour la dernière connexion
            user.last_login = timezone.now()
            user.save()
            
            return Response({
                'token': token.key,
                'user': UserSerializer(user).data,
                'message': 'Connexion réussie'
            })
        
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
    
    @action(detail=False, methods=['post'])
    def logout(self, request):
        """Déconnexion et suppression du token"""
        try:
            # Supprimer le token de l'utilisateur
            request.user.auth_token.delete()
            return Response({'message': 'Déconnexion réussie'})
        except:
            return Response({'message': 'Déconnexion réussie'})
    
    @action(detail=False, methods=['get'])
    def me(self, request):
        """Informations de l'utilisateur connecté"""
        serializer = UserSerializer(request.user)
        return Response(serializer.data)


class UserViewSet(viewsets.ViewSet):
    """
    ViewSet pour la gestion du profil utilisateur
    
    Endpoints disponibles:
    - GET /api/users/profile/ : Profil utilisateur
    - PUT /api/users/profile/ : Modifier le profil
    - POST /api/users/change-password/ : Changer le mot de passe
    - GET /api/users/stats/ : Statistiques utilisateur
    """
    
    permission_classes = [permissions.IsAuthenticated]
    
    @action(detail=False, methods=['get', 'put'])
    def profile(self, request):
        """Récupérer ou modifier le profil utilisateur"""
        if request.method == 'GET':
            serializer = UserSerializer(request.user)
            return Response(serializer.data)
        
        elif request.method == 'PUT':
            serializer = UserUpdateSerializer(request.user, data=request.data)
            if serializer.is_valid():
                serializer.save()
                return Response(serializer.data)
            return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
    
    @action(detail=False, methods=['post'])
    def change_password(self, request):
        """Changer le mot de passe"""
        serializer = ChangePasswordSerializer(data=request.data, context={'request': request})
        
        if serializer.is_valid():
            serializer.save()
            
            # Régénérer le token après changement de mot de passe
            try:
                request.user.auth_token.delete()
            except:
                pass
            
            token = Token.objects.create(user=request.user)
            
            return Response({
                'message': 'Mot de passe modifié avec succès',
                'new_token': token.key
            })
        
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
    
    @action(detail=False, methods=['get'])
    def stats(self, request):
        """Statistiques de l'utilisateur"""
        user = request.user
        today = timezone.now().date()
        
        # Compter les patients
        total_patients = user.patient_set.count()
        
        # Compter les rendez-vous
        total_appointments = 0
        appointments_today = 0
        appointments_this_week = 0
        appointments_this_month = 0
        
        for patient in user.patient_set.all():
            patient_appointments = patient.rendez_vous.all()
            total_appointments += patient_appointments.count()
            
            appointments_today += patient_appointments.filter(date_rdv=today).count()
            
            # Cette semaine
            week_start = today - timedelta(days=today.weekday())
            week_end = week_start + timedelta(days=6)
            appointments_this_week += patient_appointments.filter(
                date_rdv__range=[week_start, week_end]
            ).count()
            
            # Ce mois
            appointments_this_month += patient_appointments.filter(
                date_rdv__year=today.year,
                date_rdv__month=today.month
            ).count()
        
        # Patients récents (derniers 30 jours)
        recent_patients_qs = user.patient_set.filter(
            created_at__gte=today - timedelta(days=30)
        ).order_by('-created_at')[:5]
        
        recent_patients = []
        for patient in recent_patients_qs:
            recent_patients.append({
                'id': patient.id,
                'name': patient.full_name,
                'created_at': patient.created_at,
                'phone': patient.telephone
            })
        
        # Prochains rendez-vous
        upcoming_appointments = []
        for patient in user.patient_set.all():
            upcoming_rdv = patient.rendez_vous.filter(
                date_rdv__gte=today,
                status__in=['planifie', 'confirme']
            ).order_by('date_rdv', 'heure_rdv')[:5]
            
            for rdv in upcoming_rdv:
                upcoming_appointments.append({
                    'id': rdv.id,
                    'patient_name': patient.full_name,
                    'date': rdv.date_rdv,
                    'time': rdv.heure_rdv,
                    'type': rdv.get_type_rdv_display(),
                    'status': rdv.get_status_display()
                })
        
        # Trier les prochains RDV par date
        upcoming_appointments.sort(key=lambda x: (x['date'], x['time']))
        upcoming_appointments = upcoming_appointments[:10]
        
        stats_data = {
            'total_patients': total_patients,
            'total_appointments': total_appointments,
            'appointments_today': appointments_today,
            'appointments_this_week': appointments_this_week,
            'appointments_this_month': appointments_this_month,
            'recent_patients': recent_patients,
            'upcoming_appointments': upcoming_appointments
        }
        
        serializer = UserStatsSerializer(stats_data)
        return Response(serializer.data)
    
    @action(detail=False, methods=['get'])
    def dashboard(self, request):
        """Données pour le tableau de bord"""
        user = request.user
        today = timezone.now().date()
        
        # Statistiques rapides
        stats = self.stats(request).data
        
        # Rendez-vous d'aujourd'hui détaillés
        today_appointments = []
        for patient in user.patient_set.all():
            rdv_today = patient.rendez_vous.filter(date_rdv=today)
            for rdv in rdv_today:
                today_appointments.append({
                    'id': rdv.id,
                    'patient': {
                        'id': patient.id,
                        'name': patient.full_name,
                        'phone': patient.telephone
                    },
                    'time': rdv.heure_rdv,
                    'duration': rdv.duree,
                    'type': rdv.get_type_rdv_display(),
                    'status': rdv.status,
                    'motif': rdv.motif
                })
        
        # Trier par heure
        today_appointments.sort(key=lambda x: x['time'])
        
        # Alertes et notifications
        alerts = []
        
        # Conflits d'horaires aujourd'hui
        conflicts_today = 0
        # ... logique pour détecter les conflits
        
        if conflicts_today > 0:
            alerts.append({
                'type': 'warning',
                'message': f'{conflicts_today} conflit(s) d\'horaire détecté(s) aujourd\'hui'
            })
        
        # Patients sans RDV depuis longtemps
        inactive_patients = user.patient_set.filter(
            rendez_vous__isnull=True,
            created_at__lt=today - timedelta(days=90)
        ).count()
        
        if inactive_patients > 0:
            alerts.append({
                'type': 'info',
                'message': f'{inactive_patients} patient(s) sans rendez-vous depuis plus de 3 mois'
            })
        
        return Response({
            'stats': stats,
            'today_appointments': today_appointments,
            'alerts': alerts,
            'user': UserSerializer(user).data
        })
