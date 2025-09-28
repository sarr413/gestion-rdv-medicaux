from django import forms
from .models import RendezVous
from patients.models import Patient


class RendezVousForm(forms.ModelForm):
    class Meta:
        model = RendezVous
        fields = [
            'patient', 'date_rdv', 'heure_rdv', 'duree', 
            'type_rdv', 'status', 'motif', 'notes'
        ]
        widgets = {
            'patient': forms.Select(attrs={'class': 'form-control'}),
            'date_rdv': forms.DateInput(attrs={'class': 'form-control', 'type': 'date'}),
            'heure_rdv': forms.TimeInput(attrs={'class': 'form-control', 'type': 'time'}),
            'duree': forms.NumberInput(attrs={'class': 'form-control', 'min': '15', 'max': '120', 'step': '15'}),
            'type_rdv': forms.Select(attrs={'class': 'form-control'}),
            'status': forms.Select(attrs={'class': 'form-control'}),
            'motif': forms.Textarea(attrs={'class': 'form-control', 'rows': 3, 'placeholder': 'Motif de la consultation'}),
            'notes': forms.Textarea(attrs={'class': 'form-control', 'rows': 4, 'placeholder': 'Notes additionnelles'}),
        }
        labels = {
            'patient': 'Patient',
            'date_rdv': 'Date du rendez-vous',
            'heure_rdv': 'Heure du rendez-vous',
            'duree': 'Durée (minutes)',
            'type_rdv': 'Type de rendez-vous',
            'status': 'Statut',
            'motif': 'Motif',
            'notes': 'Notes',
        }

    def __init__(self, *args, **kwargs):
        user = kwargs.pop('user', None)
        super().__init__(*args, **kwargs)
        
        if user:
            self.fields['patient'].queryset = Patient.objects.filter(docteur=user)


class QuickAppointmentForm(forms.ModelForm):
    """Formulaire rapide pour créer un rendez-vous"""
    class Meta:
        model = RendezVous
        fields = ['patient', 'date_rdv', 'heure_rdv', 'motif']
        widgets = {
            'patient': forms.Select(attrs={'class': 'form-control'}),
            'date_rdv': forms.DateInput(attrs={'class': 'form-control', 'type': 'date'}),
            'heure_rdv': forms.TimeInput(attrs={'class': 'form-control', 'type': 'time'}),
            'motif': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Motif de la consultation'}),
        }

    def __init__(self, *args, **kwargs):
        user = kwargs.pop('user', None)
        super().__init__(*args, **kwargs)
        
        if user:
            self.fields['patient'].queryset = Patient.objects.filter(docteur=user)
