from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.core.paginator import Paginator
from django.utils import timezone
from django.db import models
from .models import RendezVous
from .forms import RendezVousForm, QuickAppointmentForm
from datetime import datetime, timedelta


@login_required
def appointment_list(request):
    """Liste des rendez-vous"""
    appointments = RendezVous.objects.filter(docteur=request.user).order_by('date_rdv', 'heure_rdv')
    
    # Filtres
    status = request.GET.get('status')
    date_filter = request.GET.get('date')
    search = request.GET.get('search')
    
    if status:
        appointments = appointments.filter(status=status)
    
    if date_filter:
        if date_filter == 'today':
            appointments = appointments.filter(date_rdv__date=timezone.now().date())
        elif date_filter == 'week':
            start_week = timezone.now().date()
            end_week = start_week + timedelta(days=7)
            appointments = appointments.filter(date_rdv__date__range=[start_week, end_week])
        elif date_filter == 'month':
            appointments = appointments.filter(
                date_rdv__year=timezone.now().year,
                date_rdv__month=timezone.now().month
            )
    
    if search:
        appointments = appointments.filter(
            models.Q(patient__nom__icontains=search) |
            models.Q(patient__prenom__icontains=search) |
            models.Q(motif__icontains=search)
        )
    
    # Pagination
    paginator = Paginator(appointments, 15)
    page_number = request.GET.get('page')
    appointments = paginator.get_page(page_number)
    
    context = {
        'appointments': appointments,
        'status': status,
        'date_filter': date_filter,
        'search': search,
        'status_choices': RendezVous.STATUS_CHOICES,
    }
    return render(request, 'appointments/appointment_list.html', context)


@login_required
def appointment_detail(request, pk):
    """Détail d'un rendez-vous"""
    appointment = get_object_or_404(RendezVous, pk=pk, docteur=request.user)
    
    context = {
        'appointment': appointment,
    }
    return render(request, 'appointments/appointment_detail.html', context)


@login_required
def appointment_create(request):
    """Créer un nouveau rendez-vous"""
    if request.method == 'POST':
        form = RendezVousForm(request.POST, user=request.user)
        if form.is_valid():
            appointment = form.save(commit=False)
            appointment.docteur = request.user
            appointment.save()
            messages.success(request, 'Rendez-vous créé avec succès!')
            return redirect('appointments:appointment_detail', pk=appointment.pk)
    else:
        form = RendezVousForm(user=request.user)
    
    return render(request, 'appointments/appointment_form.html', {'form': form, 'title': 'Nouveau Rendez-vous'})


@login_required
def appointment_update(request, pk):
    """Modifier un rendez-vous"""
    appointment = get_object_or_404(RendezVous, pk=pk, docteur=request.user)
    
    if request.method == 'POST':
        form = RendezVousForm(request.POST, instance=appointment, user=request.user)
        if form.is_valid():
            form.save()
            messages.success(request, 'Rendez-vous modifié avec succès!')
            return redirect('appointments:appointment_detail', pk=appointment.pk)
    else:
        form = RendezVousForm(instance=appointment, user=request.user)
    
    return render(request, 'appointments/appointment_form.html', {'form': form, 'title': 'Modifier Rendez-vous'})


@login_required
def appointment_delete(request, pk):
    """Supprimer un rendez-vous"""
    appointment = get_object_or_404(RendezVous, pk=pk, docteur=request.user)
    
    if request.method == 'POST':
        appointment.delete()
        messages.success(request, 'Rendez-vous supprimé avec succès!')
        return redirect('appointments:appointment_list')
    
    return render(request, 'appointments/appointment_confirm_delete.html', {'appointment': appointment})


@login_required
def quick_appointment(request):
    """Création rapide d'un rendez-vous"""
    if request.method == 'POST':
        form = QuickAppointmentForm(request.POST, user=request.user)
        if form.is_valid():
            appointment = form.save(commit=False)
            appointment.docteur = request.user
            appointment.save()
            messages.success(request, 'Rendez-vous créé rapidement!')
            return redirect('core:dashboard')
    else:
        form = QuickAppointmentForm(user=request.user)
    
    return render(request, 'appointments/quick_appointment.html', {'form': form})
