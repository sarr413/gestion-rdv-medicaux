from django import forms
from .models import Patient


class PatientForm(forms.ModelForm):
    class Meta:
        model = Patient
        fields = [
            'nom', 'prenom', 'date_naissance', 'sexe', 'telephone', 
            'email', 'adresse', 'profession', 'personne_contact', 
            'telephone_contact', 'notes_medicales'
        ]
        widgets = {
            'nom': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Nom du patient'}),
            'prenom': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Prénom du patient'}),
            'date_naissance': forms.DateInput(attrs={'class': 'form-control', 'type': 'date'}),
            'sexe': forms.Select(attrs={'class': 'form-control'}),
            'telephone': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Numéro de téléphone'}),
            'email': forms.EmailInput(attrs={'class': 'form-control', 'placeholder': 'Email (optionnel)'}),
            'adresse': forms.Textarea(attrs={'class': 'form-control', 'rows': 3, 'placeholder': 'Adresse'}),
            'profession': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Profession'}),
            'personne_contact': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Personne à contacter'}),
            'telephone_contact': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Téléphone contact'}),
            'notes_medicales': forms.Textarea(attrs={'class': 'form-control', 'rows': 4, 'placeholder': 'Notes médicales'}),
        }
        labels = {
            'nom': 'Nom',
            'prenom': 'Prénom',
            'date_naissance': 'Date de naissance',
            'sexe': 'Sexe',
            'telephone': 'Téléphone',
            'email': 'Email',
            'adresse': 'Adresse',
            'profession': 'Profession',
            'personne_contact': 'Personne à contacter',
            'telephone_contact': 'Téléphone contact',
            'notes_medicales': 'Notes médicales',
        }
