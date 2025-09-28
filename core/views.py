from django.shortcuts import render
from django.contrib.auth.decorators import login_required
from django.contrib.auth.models import User
from appointments.models import RendezVous
from patients.models import Patient
from django.utils import timezone
from datetime import datetime, timedelta


def home(request):
    """Page d'accueil"""
    return render(request, 'core/home.html')


@login_required
def dashboard(request):
    """Tableau de bord principal"""
    user = request.user
    today = timezone.now().date()
    
    # Statistiques
    total_appointments = RendezVous.objects.filter(docteur=user).count()
    total_patients = Patient.objects.filter(docteur=user).count()
    
    # Rendez-vous du jour
    today_appointments = RendezVous.objects.filter(
        docteur=user,
        date_rdv__date=today
    ).order_by('heure_rdv')
    
    context = {
        'user': user,
        'total_appointments': total_appointments,
        'total_patients': total_patients,
        'today_appointments': today_appointments,
        'today': today,
    }
    
    return render(request, 'core/dashboard.html', context)
