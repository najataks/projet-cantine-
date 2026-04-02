from django import forms
from .models import Menu, TableNutrition, Repas

class MenuForm(forms.ModelForm):
    class Meta:
        model = Menu
        fields = ['date_menu', 'type_menu', 'price']
        widgets = {
            'date_menu': forms.DateInput(attrs={'type': 'date'}),
            'type_menu': forms.TextInput(attrs={'placeholder': 'Ex: Lunch'}),
            'price': forms.NumberInput(attrs={
                'step': '0.01',
                'min': '0',
                'placeholder': 'Ex: 35.00'
            }),
        }

class TableNutritionForm(forms.ModelForm):
    class Meta:
        model = TableNutrition
        fields = ['nom_repas', 'calories', 'proteines', 'lipides', 'glucides']
        widgets = {
            'nom_repas': forms.TextInput(attrs={'placeholder': 'Ex: Poulet rôti'}),
        }

class RepasForm(forms.ModelForm):
    class Meta:
        model = Repas
        fields = ['prix', 'nutrition']  
        
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['prix'].widget.attrs.update({
            'class': 'w-full px-4 py-3 border border-gray-300 rounded-xl focus:ring-2 focus:ring-primary focus:border-transparent'
        })

    def clean_nom_repas(self):
        nom_repas = self.cleaned_data.get('nom_repas')

        if nom_repas:
            nom_repas = nom_repas.strip()
            if not nom_repas:
                return nom_repas

            # Recherche insensible à la casse et aux espaces
            queryset = TableNutrition.objects.filter(nom_repas__iexact=nom_repas)

            # Si on modifie un repas existant, on exclut l'instance courante
            if self.instance and self.instance.pk:
                queryset = queryset.exclude(pk=self.instance.pk)

            if queryset.exists():
                raise forms.ValidationError(
                    "Un repas avec ce nom existe déjà. Veuillez choisir un nom différent."
                )

        return nom_repas   