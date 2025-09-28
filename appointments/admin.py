from django.contrib import admin
from .models import RendezVous


@admin.register(RendezVous)
class RendezVousAdmin(admin.ModelAdmin):
    list_display = ['patient', 'docteur', 'date_rdv', 'heure_rdv', 'type_rdv', 'status', 'created_at']
    list_filter = ['status', 'type_rdv', 'docteur', 'date_rdv']
    search_fields = ['patient__nom', 'patient__prenom', 'motif']
    readonly_fields = ['created_at', 'updated_at']
    date_hierarchy = 'date_rdv'
    
    fieldsets = (
        ('Informations principales', {
            'fields': ('docteur', 'patient', 'date_rdv', 'heure_rdv', 'duree')
        }),
        ('Détails du rendez-vous', {
            'fields': ('type_rdv', 'status', 'motif', 'notes')
        }),
        ('Système', {
            'fields': ('rappel_envoye', 'created_at', 'updated_at'),
            'classes': ('collapse',)
        })
    )
