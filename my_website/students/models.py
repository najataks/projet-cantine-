from django.db import models
from simple_history.models import HistoricalRecords

class Eleve(models.Model):
    nom = models.CharField(max_length=20)
    prenom = models.CharField(max_length=20)
    classe = models.CharField(max_length=10)
    age = models.IntegerField()
    allergies = models.ManyToManyField('Allergie')
    history = HistoricalRecords()

    def __str__(self):
        return f"{self.prenom} {self.nom}"

class Allergie(models.Model):
    libelle_allergie = models.CharField(max_length=30)
    history = HistoricalRecords()

    def __str__(self):
        return self.libelle_allergie

    