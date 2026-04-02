from django import forms
from .models import Paiement, Depense

class PaiementForm(forms.ModelForm):
    class Meta:
        model = Paiement
        fields = ['parent', 'eleve', 'montant', 'mode']
        widgets = {
            'parent': forms.Select(attrs={'class': 'w-full px-6 py-4 text-lg border-2 border-gray-200 rounded-2xl bg-white/70 focus:outline-none focus:border-primary'}),
            'eleve': forms.Select(attrs={'class': 'w-full px-6 py-4 text-lg border-2 border-gray-200 rounded-2xl bg-white/70 focus:outline-none focus:border-primary'}),
            'montant': forms.NumberInput(attrs={'step': '0.01', 'class': 'w-full px-6 py-4 text-lg border-2 border-gray-200 rounded-2xl bg-white/70 focus:outline-none focus:border-primary'}),
            'mode': forms.Select(attrs={'class': 'w-full px-6 py-4 text-lg border-2 border-gray-200 rounded-2xl bg-white/70 focus:outline-none focus:border-primary'}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['eleve'].required = False


class DepenseForm(forms.ModelForm):
    class Meta:
        model = Depense
        fields = ['description', 'categorie', 'montant']
        widgets = {
            'description': forms.TextInput(attrs={'class': 'w-full px-6 py-4 text-lg border-2 border-gray-200 rounded-2xl bg-white/70 focus:outline-none focus:border-primary'}),
            'categorie': forms.Select(attrs={'class': 'w-full px-6 py-4 text-lg border-2 border-gray-200 rounded-2xl bg-white/70 focus:outline-none focus:border-primary'}),
            'montant': forms.NumberInput(attrs={'step': '0.01', 'class': 'w-full px-6 py-4 text-lg border-2 border-gray-200 rounded-2xl bg-white/70 focus:outline-none focus:border-primary'}),
        }