from django.db import models
from django.contrib.auth.models import User
from parents.models import Parent
from students.models import Eleve
from simple_history.models import HistoricalRecords

class Paiement(models.Model):
    MODE_CHOICES = [
        ("cash", "Espèces"),
        ("card", "Carte"),
        ("transfer", "Virement"),
    ]

    parent = models.ForeignKey(
        Parent,
        on_delete=models.CASCADE,
        related_name="paiements"
    )
    eleve = models.ForeignKey(
        Eleve,
        on_delete=models.SET_NULL,
        null=True,
        blank=True
    )
    montant = models.DecimalField(max_digits=8, decimal_places=2)
    mode = models.CharField(max_length=20, choices=MODE_CHOICES)
    date = models.DateField(auto_now_add=True)
    history = HistoricalRecords()

    def __str__(self):
        return f"Paiement {self.montant} MAD - {self.parent}"

class Depense(models.Model):
    CATEGORIE_CHOICES = [
        ("ingredients", "Ingrédients"),
        ("utilities", "Eau / Gaz / Électricité"),
        ("equipment", "Équipement"),
        ("other", "Autre"),
    ]

    description = models.CharField(max_length=100)
    categorie = models.CharField(max_length=50, choices=CATEGORIE_CHOICES)
    montant = models.DecimalField(max_digits=8, decimal_places=2)
    date = models.DateField(auto_now_add=True)
    history = HistoricalRecords()

    def __str__(self):
        return f"{self.description} - {self.montant} MAD"

class FluxFinancier(models.Model):
    TYPE_CHOICES = [
        ("in", "Entrée"),
        ("out", "Sortie"),
    ]

    type = models.CharField(max_length=3, choices=TYPE_CHOICES)
    montant = models.DecimalField(max_digits=8, decimal_places=2)
    date = models.DateField(auto_now_add=True)
    source = models.CharField(max_length=150)
    history = HistoricalRecords()

    def __str__(self):
        signe = "+" if self.type == "in" else "-"
        return f"{signe}{self.montant} MAD ({self.source})"
