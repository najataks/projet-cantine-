from django.db import models
from simple_history.models import HistoricalRecords

class TableNutrition(models.Model):
    nom_repas = models.CharField(max_length=30)
    calories = models.IntegerField()
    proteines = models.IntegerField()
    lipides = models.IntegerField()
    glucides = models.IntegerField(default=0)
    history = HistoricalRecords()

class Repas(models.Model):
    prix = models.DecimalField(max_digits=6, decimal_places=2)
    nutrition = models.ForeignKey(TableNutrition, on_delete=models.CASCADE)
    history = HistoricalRecords()

    def __str__(self):
        return self.nutrition.nom_repas

class Menu(models.Model):
    date_menu = models.DateField()
    type_menu = models.CharField(max_length=20)
    
    repas = models.ManyToManyField(Repas, blank=True)
    
    # This will store the total price of selected meals
    price = models.DecimalField(max_digits=8, decimal_places=2, default=0)
    history = HistoricalRecords()

    def __str__(self):
        return f"{self.date_menu} - {self.type_menu}"

    # Optional: for admin display
    def total_price(self):
        return sum(repas.prix for repas in self.repas.all()) or 0

    total_price.short_description = "Prix calculé"

    # Auto-save the total whenever the menu is saved
    def save(self, *args, **kwargs):
        super().save(*args, **kwargs)  # Save first to ensure M2M is linked
        
        # Recalculate and save the total price
        new_total = sum(repas.prix for repas in self.repas.all()) or 0
        if self.price != new_total:
            self.price = new_total
            super().save(update_fields=['price'])  # Only update price field

    def __str__(self):
        return f"{self.date_menu} - {self.type_menu}"


