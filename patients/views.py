from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.core.paginator import Paginator
from django.db import models
from .models import Patient
from .forms import PatientForm


@login_required
def patient_list(request):
    """Liste des patients"""
    patients = Patient.objects.filter(docteur=request.user).order_by('-created_at')
    
    # Recherche
    search = request.GET.get('search')
    if search:
        patients = patients.filter(
            models.Q(nom__icontains=search) |
            models.Q(prenom__icontains=search) |
            models.Q(telephone__icontains=search)
        )
    
    # Pagination
    paginator = Paginator(patients, 10)
    page_number = request.GET.get('page')
    patients = paginator.get_page(page_number)
    
    context = {
        'patients': patients,
        'search': search,
    }
    return render(request, 'patients/patient_list.html', context)


@login_required
def patient_detail(request, pk):
    """Détail d'un patient"""
    patient = get_object_or_404(Patient, pk=pk, docteur=request.user)
    rendez_vous = patient.rendez_vous.all().order_by('-date_rdv')
    
    context = {
        'patient': patient,
        'rendez_vous': rendez_vous,
    }
    return render(request, 'patients/patient_detail.html', context)


@login_required
def patient_create(request):
    """Créer un nouveau patient"""
    if request.method == 'POST':
        form = PatientForm(request.POST)
        if form.is_valid():
            patient = form.save(commit=False)
            patient.docteur = request.user
            patient.save()
            messages.success(request, 'Patient créé avec succès!')
            return redirect('patients:patient_detail', pk=patient.pk)
    else:
        form = PatientForm()
    
    return render(request, 'patients/patient_form.html', {'form': form, 'title': 'Nouveau Patient'})


@login_required
def patient_update(request, pk):
    """Modifier un patient"""
    patient = get_object_or_404(Patient, pk=pk, docteur=request.user)
    
    if request.method == 'POST':
        form = PatientForm(request.POST, instance=patient)
        if form.is_valid():
            form.save()
            messages.success(request, 'Patient modifié avec succès!')
            return redirect('patients:patient_detail', pk=patient.pk)
    else:
        form = PatientForm(instance=patient)
    
    return render(request, 'patients/patient_form.html', {'form': form, 'title': 'Modifier Patient'})


@login_required
def patient_delete(request, pk):
    """Supprimer un patient"""
    patient = get_object_or_404(Patient, pk=pk, docteur=request.user)
    
    if request.method == 'POST':
        patient.delete()
        messages.success(request, 'Patient supprimé avec succès!')
        return redirect('patients:patient_list')
    
    return render(request, 'patients/patient_confirm_delete.html', {'patient': patient})
