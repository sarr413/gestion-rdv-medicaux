from django.db import models
from django.contrib.auth.models import User
from patients.models import Patient


class RendezVous(models.Model):
    STATUS_CHOICES = [
        ('planifie', 'Planifié'),
        ('confirme', 'Confirmé'),
        ('en_cours', 'En cours'),
        ('termine', 'Terminé'),
        ('annule', 'Annulé'),
        ('reporte', 'Reporté'),
    ]
    
    TYPE_CHOICES = [
        ('consultation', 'Consultation'),
        ('controle', 'Contrôle'),
        ('urgence', 'Urgence'),
        ('suivi', 'Suivi'),
    ]
    
    docteur = models.ForeignKey(User, on_delete=models.CASCADE, related_name='rendez_vous_docteur')
    patient = models.ForeignKey(Patient, on_delete=models.CASCADE, related_name='rendez_vous')
    date_rdv = models.DateTimeField()
    heure_rdv = models.TimeField()
    duree = models.PositiveIntegerField(default=30, help_text="Durée en minutes")
    type_rdv = models.CharField(max_length=20, choices=TYPE_CHOICES, default='consultation')
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='planifie')
    motif = models.TextField(blank=True, null=True)
    notes = models.TextField(blank=True, null=True)
    rappel_envoye = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['date_rdv', 'heure_rdv']
        verbose_name = 'Rendez-vous'
        verbose_name_plural = 'Rendez-vous'

    def __str__(self):
        return f"{self.patient.full_name} - {self.date_rdv.strftime('%d/%m/%Y')} à {self.heure_rdv.strftime('%H:%M')}"

    @property
    def is_today(self):
        from django.utils import timezone
        return self.date_rdv.date() == timezone.now().date()

    @property
    def is_past(self):
        from django.utils import timezone
        return self.date_rdv < timezone.now()

    @property
    def status_color(self):
        colors = {
            'planifie': 'primary',
            'confirme': 'info',
            'en_cours': 'warning',
            'termine': 'success',
            'annule': 'danger',
            'reporte': 'secondary',
        }
        return colors.get(self.status, 'primary')
