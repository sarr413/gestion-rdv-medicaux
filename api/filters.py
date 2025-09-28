import django_filters
from django.db.models import Q
from datetime import date, timedelta
from patients.models import Patient
from appointments.models import RendezVous


class PatientFilter(django_filters.FilterSet):
    """Filtres avancés pour les patients"""
    
    # Recherche par nom complet
    name = django_filters.CharFilter(method='filter_by_name', label='Nom complet')
    
    # Filtre par âge
    age_min = django_filters.NumberFilter(method='filter_age_min', label='Âge minimum')
    age_max = django_filters.NumberFilter(method='filter_age_max', label='Âge maximum')
    
    # Filtre par présence de rendez-vous
    has_appointments = django_filters.BooleanFilter(
        method='filter_has_appointments', 
        label='A des rendez-vous'
    )
    
    # Filtre par date de création
    created_after = django_filters.DateFilter(
        field_name='created_at', 
        lookup_expr='gte',
        label='Créé après'
    )
    created_before = django_filters.DateFilter(
        field_name='created_at', 
        lookup_expr='lte',
        label='Créé avant'
    )
    
    # Filtre par dernière activité
    last_appointment_after = django_filters.DateFilter(
        method='filter_last_appointment_after',
        label='Dernier RDV après'
    )
    
    class Meta:
        model = Patient
        fields = {
            'sexe': ['exact'],
            'profession': ['exact', 'icontains'],
            'telephone': ['exact', 'icontains'],
            'email': ['exact', 'icontains'],
        }
    
    def filter_by_name(self, queryset, name, value):
        """Recherche par nom ou prénom"""
        return queryset.filter(
            Q(nom__icontains=value) | Q(prenom__icontains=value)
        )
    
    def filter_age_min(self, queryset, name, value):
        """Filtre par âge minimum"""
        if value:
            max_birth_date = date.today() - timedelta(days=value * 365)
            return queryset.filter(date_naissance__lte=max_birth_date)
        return queryset
    
    def filter_age_max(self, queryset, name, value):
        """Filtre par âge maximum"""
        if value:
            min_birth_date = date.today() - timedelta(days=value * 365)
            return queryset.filter(date_naissance__gte=min_birth_date)
        return queryset
    
    def filter_has_appointments(self, queryset, name, value):
        """Filtre par présence de rendez-vous"""
        if value is True:
            return queryset.filter(rendez_vous__isnull=False).distinct()
        elif value is False:
            return queryset.filter(rendez_vous__isnull=True)
        return queryset
    
    def filter_last_appointment_after(self, queryset, name, value):
        """Filtre par date du dernier rendez-vous"""
        if value:
            return queryset.filter(rendez_vous__date_rdv__gte=value).distinct()
        return queryset


class RendezVousFilter(django_filters.FilterSet):
    """Filtres avancés pour les rendez-vous"""
    
    # Filtre par patient (nom)
    patient_name = django_filters.CharFilter(
        method='filter_patient_name',
        label='Nom du patient'
    )
    
    # Filtre par période
    date_from = django_filters.DateFilter(
        field_name='date_rdv',
        lookup_expr='gte',
        label='À partir du'
    )
    date_to = django_filters.DateFilter(
        field_name='date_rdv',
        lookup_expr='lte',
        label='Jusqu\'au'
    )
    
    # Filtre par heure
    time_from = django_filters.TimeFilter(
        field_name='heure_rdv',
        lookup_expr='gte',
        label='À partir de'
    )
    time_to = django_filters.TimeFilter(
        field_name='heure_rdv',
        lookup_expr='lte',
        label='Jusqu\'à'
    )
    
    # Filtres prédéfinis
    today = django_filters.BooleanFilter(
        method='filter_today',
        label='Aujourd\'hui'
    )
    this_week = django_filters.BooleanFilter(
        method='filter_this_week',
        label='Cette semaine'
    )
    upcoming = django_filters.BooleanFilter(
        method='filter_upcoming',
        label='À venir'
    )
    
    # Filtre par durée
    duration_min = django_filters.NumberFilter(
        field_name='duree',
        lookup_expr='gte',
        label='Durée minimum (min)'
    )
    duration_max = django_filters.NumberFilter(
        field_name='duree',
        lookup_expr='lte',
        label='Durée maximum (min)'
    )
    
    class Meta:
        model = RendezVous
        fields = {
            'status': ['exact', 'in'],
            'type_rdv': ['exact', 'in'],
            'patient': ['exact'],
        }
    
    def filter_patient_name(self, queryset, name, value):
        """Recherche par nom du patient"""
        return queryset.filter(
            Q(patient__nom__icontains=value) | 
            Q(patient__prenom__icontains=value)
        )
    
    def filter_today(self, queryset, name, value):
        """Filtre pour aujourd'hui"""
        if value:
            return queryset.filter(date_rdv=date.today())
        return queryset
    
    def filter_this_week(self, queryset, name, value):
        """Filtre pour cette semaine"""
        if value:
            today = date.today()
            week_start = today - timedelta(days=today.weekday())
            week_end = week_start + timedelta(days=6)
            return queryset.filter(date_rdv__range=[week_start, week_end])
        return queryset
    
    def filter_upcoming(self, queryset, name, value):
        """Filtre pour les rendez-vous à venir"""
        if value:
            return queryset.filter(
                date_rdv__gte=date.today(),
                status__in=['planifie', 'confirme']
            )
        return queryset


class DateRangeFilter(django_filters.FilterSet):
    """Filtre générique pour les plages de dates"""
    
    PERIOD_CHOICES = [
        ('today', 'Aujourd\'hui'),
        ('yesterday', 'Hier'),
        ('this_week', 'Cette semaine'),
        ('last_week', 'Semaine dernière'),
        ('this_month', 'Ce mois'),
        ('last_month', 'Mois dernier'),
        ('this_year', 'Cette année'),
    ]
    
    period = django_filters.ChoiceFilter(
        choices=PERIOD_CHOICES,
        method='filter_by_period',
        label='Période'
    )
    
    def filter_by_period(self, queryset, name, value):
        """Filtre par période prédéfinie"""
        today = date.today()
        
        if value == 'today':
            return queryset.filter(date_rdv=today)
        
        elif value == 'yesterday':
            yesterday = today - timedelta(days=1)
            return queryset.filter(date_rdv=yesterday)
        
        elif value == 'this_week':
            week_start = today - timedelta(days=today.weekday())
            week_end = week_start + timedelta(days=6)
            return queryset.filter(date_rdv__range=[week_start, week_end])
        
        elif value == 'last_week':
            week_start = today - timedelta(days=today.weekday() + 7)
            week_end = week_start + timedelta(days=6)
            return queryset.filter(date_rdv__range=[week_start, week_end])
        
        elif value == 'this_month':
            return queryset.filter(
                date_rdv__year=today.year,
                date_rdv__month=today.month
            )
        
        elif value == 'last_month':
            if today.month == 1:
                last_month = 12
                year = today.year - 1
            else:
                last_month = today.month - 1
                year = today.year
            
            return queryset.filter(
                date_rdv__year=year,
                date_rdv__month=last_month
            )
        
        elif value == 'this_year':
            return queryset.filter(date_rdv__year=today.year)
        
        return queryset
