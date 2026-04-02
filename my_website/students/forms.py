# eleves/forms.py

from django import forms
from django.core.exceptions import ValidationError
from .models import Eleve

class EleveForm(forms.ModelForm):
    class Meta:
        model = Eleve
        fields = ['prenom', 'nom', 'age', 'classe']
        widgets = {
            'prenom': forms.TextInput(attrs={
                'class': 'w-full px-4 py-3 border border-gray-300 rounded-xl focus:ring-2 focus:ring-primary focus:border-primary transition-all',
                'placeholder': 'Prénom de l\'élève'
            }),
            'nom': forms.TextInput(attrs={
                'class': 'w-full px-4 py-3 border border-gray-300 rounded-xl focus:ring-2 focus:ring-primary focus:border-primary transition-all',
                'placeholder': 'Nom de famille'
            }),
            'age': forms.NumberInput(attrs={
                'class': 'w-full px-4 py-3 border border-gray-300 rounded-xl focus:ring-2 focus:ring-primary focus:border-primary transition-all',
                'placeholder': 'Âge',
                'min': '3',
                'max': '18'
            }),
            'classe': forms.TextInput(attrs={
                'class': 'w-full px-4 py-3 border border-gray-300 rounded-xl focus:ring-2 focus:ring-primary focus:border-primary transition-all shadow-sm',
                'placeholder': 'Ex: CE1, CE2, CE6'
            }),
        }
        labels = {
            'prenom': 'Prénom',
            'nom': 'Nom',
            'age': 'Âge',
            'classe': 'Classe',
        }

    def clean(self):
        cleaned_data = super().clean()
        prenom = cleaned_data.get('prenom')
        nom = cleaned_data.get('nom')
        age = cleaned_data.get('age')
        classe = cleaned_data.get('classe')

        if prenom and nom and age is not None and classe:
            # Check for existing student with same name, age, and class
            queryset = Eleve.objects.filter(
                prenom__iexact=prenom.strip(),
                nom__iexact=nom.strip(),
                age=age,
                classe__iexact=classe.strip()
            )

            # If we're editing, exclude the current student from the check
            if self.instance and self.instance.pk:
                queryset = queryset.exclude(pk=self.instance.pk)

            if queryset.exists():
                raise ValidationError(
                    "Cet élève existe déjà dans cette classe avec le même prénom, nom et âge."
                )

        return cleaned_data

    # No need for __init__ override anymore since allergies field is gone