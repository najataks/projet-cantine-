# finance/signals.py
from django.db.models.signals import post_save
from django.dispatch import receiver
from .models import Paiement, Depense, FluxFinancier

@receiver(post_save, sender=Paiement)
def create_flux_from_paiement(sender, instance, created, **kwargs):
    if created:
        FluxFinancier.objects.create(
            type="in",
            montant=instance.montant,
            date=instance.date,
            source=f"Paiement de {instance.parent} ({instance.mode})"
        )

@receiver(post_save, sender=Depense)
def create_flux_from_depense(sender, instance, created, **kwargs):
    if created:
        FluxFinancier.objects.create(
            type="out",
            montant=instance.montant,
            date=instance.date,
            source=f"Dépense : {instance.description} ({instance.categorie})"
        )