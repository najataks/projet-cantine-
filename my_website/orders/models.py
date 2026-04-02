# orders/models.py
from django.db import models
from students.models import Eleve  # Import Eleve mn app students
from menu.models import Repas      # Import Repas mn app menu
from django.contrib.auth.models import User
from django.contrib.contenttypes.models import ContentType
from django.contrib.contenttypes.fields import GenericForeignKey
from django.utils import timezone
from simple_history.models import HistoricalRecords


class Commande(models.Model):
    date_commande = models.DateField()
    heure_commande = models.TimeField()
    statut_paiement = models.CharField(max_length=15)
    eleve = models.ForeignKey('students.Eleve', on_delete=models.CASCADE)
    repas = models.ManyToManyField('menu.Repas', through='CommandeRepas')
    statut_service = models.CharField(max_length=20, choices=[('servie', 'Servie'), ('non_servie', 'Non servie')])
    commandee_par_parent = models.BooleanField(default=False, verbose_name="Commandée par le parent")
    history = HistoricalRecords()

class CommandeRepas(models.Model):
    commande = models.ForeignKey(Commande, on_delete=models.CASCADE)
    repas = models.ForeignKey('menu.Repas', on_delete=models.CASCADE)
    quantite = models.IntegerField()
    history = HistoricalRecords()

class ActionLog(models.Model):
    """
    Historique des actions importantes dans le système
    """
    class ActionType(models.TextChoices):
        CREATION = 'CREATION', 'Création'
        MODIFICATION = 'MODIFICATION', 'Modification'
        SUPPRESSION = 'SUPPRESSION', 'Suppression'
        VALIDATION = 'VALIDATION', 'Validation/Marquage'
        AUTRE = 'AUTRE', 'Autre'

    user = models.ForeignKey(
        User,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='action_logs',
        verbose_name="Utilisateur"
    )
    
    action_type = models.CharField(
        max_length=20,
        choices=ActionType.choices,
        verbose_name="Type d'action"
    )
    
    # Lien générique vers n'importe quel objet
    content_type = models.ForeignKey(ContentType, on_delete=models.CASCADE)
    object_id = models.PositiveIntegerField()
    content_object = GenericForeignKey('content_type', 'object_id')
    
    object_repr = models.CharField(
        max_length=200,
        verbose_name="Représentation de l'objet",
        help_text="Nom ou description courte de l'élément modifié"
    )
    
    description = models.TextField(
        blank=True,
        verbose_name="Détails / Changements"
    )
    
    ip_address = models.GenericIPAddressField(
        null=True,
        blank=True,
        verbose_name="Adresse IP"
    )
    
    created_at = models.DateTimeField(
        default=timezone.now,
        verbose_name="Date et heure",
        db_index=True
    )

    class Meta:
        verbose_name = "Action"
        verbose_name_plural = "Historique des actions"
        ordering = ['-created_at']
        indexes = [
            models.Index(fields=['content_type', 'object_id']),
            models.Index(fields=['action_type', 'created_at']),
        ]

    def __str__(self):
        user_str = self.user.get_full_name() if self.user else "Système"
        return f"{self.created_at:%Y-%m-%d %H:%M} • {user_str} • {self.action_type} • {self.object_repr}"