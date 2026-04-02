# forms.py
from django import forms
from students.models import Eleve
from menu.models import Menu
from django.db import models

class CommandeForm(forms.Form):
    # Date supprimée - gérée automatiquement dans la vue
    nom_eleve = forms.CharField(
        label="Nom de l'élève",
        max_length=100,
        widget=forms.TextInput(
            attrs={
                'class': 'w-full px-5 py-4 border-2 border-gray-200 rounded-2xl bg-white/50 backdrop-blur-sm text-lg placeholder-gray-500 focus:outline-none focus:ring-4 focus:ring-primary/20 focus:border-primary transition-all duration-300 hover:border-primary/50 shadow-lg hover:shadow-xl',
                'placeholder': 'Tapez pour chercher un élève existant...',
                'autocomplete': 'off',
                'required': True
            }
        )
    )
      
    statut_service = forms.ChoiceField(
        label="Statut service",
        choices=[
            ('', 'Choisir...'),
            ('servie', '✅ Servie'),
            ('non_servie', '❌ Non servie'),
        ],
        widget=forms.Select(
            attrs={
                'class': 'w-full px-5 py-4 border-2 border-gray-200 rounded-2xl bg-white/50 backdrop-blur-sm text-lg placeholder-gray-500 focus:outline-none focus:ring-4 focus:ring-primary/20 focus:border-primary transition-all duration-300 hover:border-primary/50 shadow-lg hover:shadow-xl',
                'required': True
            }
        )
    )
    
    menu = forms.ModelChoiceField(
        label="Menu du jour",
        queryset=Menu.objects.none(),  # Set in view (only today's menus)
        empty_label="Sélectionner le menu",
        to_field_name='id',
        widget=forms.Select(
            attrs={
                'class': 'w-full px-5 py-4 border-2 border-gray-200 rounded-2xl bg-white/50 backdrop-blur-sm text-lg placeholder-gray-500 focus:outline-none focus:ring-4 focus:ring-primary/20 focus:border-primary transition-all duration-300 hover:border-primary/50 shadow-lg hover:shadow-xl',
                'required': True
            }
        )
    )

    def __init__(self, *args, **kwargs):
        menus_du_jour = kwargs.pop('menus_du_jour', None)
        super().__init__(*args, **kwargs)
        
        if menus_du_jour:
            self.fields['menu'].queryset = menus_du_jour

# cantine/forms.py
from django import forms
from django.contrib.auth.models import User
from .models import ActionLog


class HistoriqueFilterForm(forms.Form):
    """
    Formulaire de filtres pour l'historique des actions
    """
    # Dates
    date_debut = forms.DateField(
        label="Du",
        required=False,
        widget=forms.DateInput(attrs={
            'type': 'date',
            'class': 'px-4 py-2 rounded-xl border border-gray-300 focus:ring-primary focus:border-primary'
        })
    )
    
    date_fin = forms.DateField(
        label="Au",
        required=False,
        widget=forms.DateInput(attrs={
            'type': 'date',
            'class': 'px-4 py-2 rounded-xl border border-gray-300 focus:ring-primary focus:border-primary'
        })
    )
    
    # Type d'action
    action_type = forms.ChoiceField(
        label="Type d'action",
        choices=[('', 'Tous les types')] + list(ActionLog.ActionType.choices),
        required=False,
        widget=forms.Select(attrs={
            'class': 'px-4 py-2 rounded-xl border border-gray-300 focus:ring-primary focus:border-primary bg-white'
        })
    )
    
    # Utilisateur
    user = forms.ModelChoiceField(
        label="Utilisateur",
        queryset=User.objects.filter(is_active=True).order_by('username'),
        required=False,
        empty_label="Tous les utilisateurs",
        widget=forms.Select(attrs={
            'class': 'px-4 py-2 rounded-xl border border-gray-300 focus:ring-primary focus:border-primary bg-white'
        })
    )
    
    # Recherche texte (description ou objet)
    q = forms.CharField(
        label="Rechercher",
        required=False,
        widget=forms.TextInput(attrs={
            'placeholder': 'Élève, commande, menu, allergie...',
            'class': 'w-full px-4 py-2 rounded-xl border border-gray-300 focus:ring-primary focus:border-primary'
        })
    )

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        # Optionnel : rendre le champ utilisateur plus joli si tu as beaucoup d'utilisateurs
        self.fields['user'].label_from_instance = lambda obj: obj.get_full_name() or obj.username

    def filter_queryset(self, queryset):
        """
        Applique les filtres au queryset ActionLog
        """
        cleaned_data = self.cleaned_data
        
        # Recherche texte
        if q := cleaned_data.get('q'):
            queryset = queryset.filter(
                models.Q(object_repr__icontains=q) |
                models.Q(description__icontains=q)
            )
        
        # Type d'action
        if action_type := cleaned_data.get('action_type'):
            queryset = queryset.filter(action_type=action_type)
        
        # Utilisateur
        if user := cleaned_data.get('user'):
            queryset = queryset.filter(user=user)
        
        # Dates
        if date_debut := cleaned_data.get('date_debut'):
            queryset = queryset.filter(created_at__date__gte=date_debut)
        
        if date_fin := cleaned_data.get('date_fin'):
            queryset = queryset.filter(created_at__date__lte=date_fin)
        
        return queryset