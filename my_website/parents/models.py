
from django.db import models
from django.contrib.auth.models import User
from students.models import Eleve  # Adjust to your actual student model name/path
from simple_history.models import HistoricalRecords

class Parent(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE)
    nom = models.CharField(max_length=100)
    prenom = models.CharField(max_length=100)
    telephone = models.CharField(max_length=20, blank=True)
    email = models.EmailField(unique=True)
    enfants = models.ManyToManyField(Eleve, related_name='parents')
    history = HistoricalRecords()

    def __str__(self):
        return f"{self.prenom} {self.nom}"

    def get_enfants(self):
        return self.enfants.all()