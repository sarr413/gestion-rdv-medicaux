from rest_framework import serializers
from .models import Patient


class PatientSerializer(serializers.ModelSerializer):
    """Serializer pour le modèle Patient"""
    
    full_name = serializers.ReadOnlyField()
    age = serializers.ReadOnlyField()
    rendez_vous_count = serializers.SerializerMethodField()
    last_appointment = serializers.SerializerMethodField()
    
    class Meta:
        model = Patient
        fields = [
            'id', 'nom', 'prenom', 'full_name', 'date_naissance', 'age',
            'sexe', 'telephone', 'email', 'adresse', 'profession',
            'personne_contact', 'telephone_contact', 'notes_medicales',
            'created_at', 'updated_at', 'rendez_vous_count', 'last_appointment'
        ]
        read_only_fields = ['id', 'created_at', 'updated_at']
    
    def get_rendez_vous_count(self, obj):
        """Retourne le nombre de rendez-vous du patient"""
        return obj.rendez_vous.count()
    
    def get_last_appointment(self, obj):
        """Retourne le dernier rendez-vous du patient"""
        last_rdv = obj.rendez_vous.order_by('-date_rdv', '-heure_rdv').first()
        if last_rdv:
            return {
                'id': last_rdv.id,
                'date_rdv': last_rdv.date_rdv,
                'heure_rdv': last_rdv.heure_rdv,
                'status': last_rdv.status,
                'type_rdv': last_rdv.type_rdv
            }
        return None
    
    def validate_telephone(self, value):
        """Validation du numéro de téléphone"""
        if value and len(value) < 8:
            raise serializers.ValidationError("Le numéro de téléphone doit contenir au moins 8 chiffres.")
        return value
    
    def validate_email(self, value):
        """Validation de l'email"""
        if value:
            # Vérifier si l'email existe déjà pour un autre patient
            if self.instance:
                if Patient.objects.exclude(id=self.instance.id).filter(email=value).exists():
                    raise serializers.ValidationError("Cette adresse email est déjà utilisée.")
            else:
                if Patient.objects.filter(email=value).exists():
                    raise serializers.ValidationError("Cette adresse email est déjà utilisée.")
        return value


class PatientListSerializer(serializers.ModelSerializer):
    """Serializer simplifié pour la liste des patients"""
    
    full_name = serializers.ReadOnlyField()
    age = serializers.ReadOnlyField()
    rendez_vous_count = serializers.SerializerMethodField()
    
    class Meta:
        model = Patient
        fields = [
            'id', 'nom', 'prenom', 'full_name', 'date_naissance', 'age',
            'sexe', 'telephone', 'email', 'created_at', 'rendez_vous_count'
        ]
    
    def get_rendez_vous_count(self, obj):
        return obj.rendez_vous.count()


class PatientCreateSerializer(serializers.ModelSerializer):
    """Serializer pour la création de patients"""
    
    class Meta:
        model = Patient
        fields = [
            'nom', 'prenom', 'date_naissance', 'sexe', 'telephone',
            'email', 'adresse', 'profession', 'personne_contact',
            'telephone_contact', 'notes_medicales'
        ]
    
    def validate(self, data):
        """Validation globale des données"""
        # Vérifier que le nom et prénom sont renseignés
        if not data.get('nom') or not data.get('prenom'):
            raise serializers.ValidationError("Le nom et le prénom sont obligatoires.")
        
        # Vérifier l'âge minimum
        from datetime import date
        if data.get('date_naissance'):
            age = date.today().year - data['date_naissance'].year
            if age > 120:
                raise serializers.ValidationError("L'âge ne peut pas dépasser 120 ans.")
        
        return data
