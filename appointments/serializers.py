from rest_framework import serializers
from .models import RendezVous
from patients.serializers import PatientListSerializer
from django.utils import timezone
from datetime import datetime, time


class RendezVousSerializer(serializers.ModelSerializer):
    """Serializer complet pour le modèle RendezVous"""
    
    patient_details = PatientListSerializer(source='patient', read_only=True)
    is_today = serializers.ReadOnlyField()
    is_past = serializers.ReadOnlyField()
    status_display = serializers.CharField(source='get_status_display', read_only=True)
    type_rdv_display = serializers.CharField(source='get_type_rdv_display', read_only=True)
    
    class Meta:
        model = RendezVous
        fields = [
            'id', 'patient', 'patient_details', 'date_rdv', 'heure_rdv',
            'duree', 'type_rdv', 'type_rdv_display', 'status', 'status_display',
            'motif', 'notes', 'created_at', 'updated_at', 'is_today', 'is_past'
        ]
        read_only_fields = ['id', 'created_at', 'updated_at']
    
    def validate_date_rdv(self, value):
        """Validation de la date du rendez-vous"""
        if value < timezone.now().date():
            raise serializers.ValidationError("La date du rendez-vous ne peut pas être dans le passé.")
        return value
    
    def validate_heure_rdv(self, value):
        """Validation de l'heure du rendez-vous"""
        # Vérifier les heures d'ouverture (8h-18h)
        if value < time(8, 0) or value > time(18, 0):
            raise serializers.ValidationError("Les rendez-vous doivent être entre 8h00 et 18h00.")
        return value
    
    def validate_duree(self, value):
        """Validation de la durée"""
        if value and (value < 15 or value > 180):
            raise serializers.ValidationError("La durée doit être entre 15 et 180 minutes.")
        return value
    
    def validate(self, data):
        """Validation globale"""
        # Vérifier les conflits d'horaires
        if 'patient' in data and 'date_rdv' in data and 'heure_rdv' in data:
            patient = data['patient']
            date_rdv = data['date_rdv']
            heure_rdv = data['heure_rdv']
            duree = data.get('duree', 30)
            
            # Calculer l'heure de fin
            heure_fin = datetime.combine(date_rdv, heure_rdv)
            heure_fin = (heure_fin + timezone.timedelta(minutes=duree)).time()
            
            # Vérifier les conflits pour le même patient
            conflits = RendezVous.objects.filter(
                patient=patient,
                date_rdv=date_rdv,
                status__in=['planifie', 'confirme']
            )
            
            if self.instance:
                conflits = conflits.exclude(id=self.instance.id)
            
            for rdv in conflits:
                rdv_fin = datetime.combine(date_rdv, rdv.heure_rdv)
                rdv_fin = (rdv_fin + timezone.timedelta(minutes=rdv.duree or 30)).time()
                
                # Vérifier le chevauchement
                if not (heure_rdv >= rdv_fin or heure_fin <= rdv.heure_rdv):
                    raise serializers.ValidationError(
                        f"Conflit d'horaire avec un autre rendez-vous à {rdv.heure_rdv.strftime('%H:%M')}"
                    )
        
        return data


class RendezVousListSerializer(serializers.ModelSerializer):
    """Serializer simplifié pour la liste des rendez-vous"""
    
    patient_name = serializers.CharField(source='patient.full_name', read_only=True)
    patient_phone = serializers.CharField(source='patient.telephone', read_only=True)
    status_display = serializers.CharField(source='get_status_display', read_only=True)
    type_rdv_display = serializers.CharField(source='get_type_rdv_display', read_only=True)
    is_today = serializers.ReadOnlyField()
    
    class Meta:
        model = RendezVous
        fields = [
            'id', 'patient', 'patient_name', 'patient_phone', 'date_rdv',
            'heure_rdv', 'duree', 'type_rdv', 'type_rdv_display', 'status',
            'status_display', 'motif', 'is_today'
        ]


class RendezVousCreateSerializer(serializers.ModelSerializer):
    """Serializer pour la création rapide de rendez-vous"""
    
    class Meta:
        model = RendezVous
        fields = [
            'patient', 'date_rdv', 'heure_rdv', 'duree', 'type_rdv',
            'status', 'motif', 'notes'
        ]
    
    def validate(self, data):
        """Validation pour la création"""
        # Valeurs par défaut
        if 'duree' not in data:
            data['duree'] = 30
        if 'type_rdv' not in data:
            data['type_rdv'] = 'consultation'
        if 'status' not in data:
            data['status'] = 'planifie'
        
        return super().validate(data)


class RendezVousUpdateStatusSerializer(serializers.ModelSerializer):
    """Serializer pour mettre à jour uniquement le statut"""
    
    class Meta:
        model = RendezVous
        fields = ['status']
    
    def validate_status(self, value):
        """Validation des transitions de statut"""
        if self.instance:
            current_status = self.instance.status
            
            # Règles de transition
            valid_transitions = {
                'planifie': ['confirme', 'annule'],
                'confirme': ['en_cours', 'annule'],
                'en_cours': ['termine', 'annule'],
                'termine': [],  # Pas de transition depuis terminé
                'annule': ['planifie']  # Peut être replanifié
            }
            
            if value not in valid_transitions.get(current_status, []):
                raise serializers.ValidationError(
                    f"Transition invalide de '{current_status}' vers '{value}'"
                )
        
        return value


class RendezVousStatsSerializer(serializers.Serializer):
    """Serializer pour les statistiques des rendez-vous"""
    
    total = serializers.IntegerField()
    today = serializers.IntegerField()
    this_week = serializers.IntegerField()
    this_month = serializers.IntegerField()
    by_status = serializers.DictField()
    by_type = serializers.DictField()
    upcoming = serializers.IntegerField()
