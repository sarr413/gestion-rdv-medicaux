from django.contrib import admin
from .models import Patient


@admin.register(Patient)
class PatientAdmin(admin.ModelAdmin):
    list_display = ['nom', 'prenom', 'telephone', 'sexe', 'age', 'docteur', 'created_at']
    list_filter = ['sexe', 'docteur', 'created_at']
    search_fields = ['nom', 'prenom', 'telephone', 'email']
    readonly_fields = ['created_at', 'updated_at']
    
    def age(self, obj):
        return obj.age
    age.short_description = 'Âge'
