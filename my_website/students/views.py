# eleves/views.py

from datetime import date
import json
from tkinter import Menu
from django.http import JsonResponse
from django.shortcuts import get_object_or_404, render, redirect
from django.contrib import messages
from .forms import EleveForm
from .models import Eleve
from orders.models import ActionLog
from .models import Allergie
from menu.models import Menu
from django.utils import timezone
from django.db import transaction
from django.contrib.auth.decorators import login_required
from orders.utils import log_action

def liste_eleves(request):
    eleves = Eleve.objects.all()
    return render(request, 'students/liststudents.html', {'eleves': eleves})


def ajouter_eleve(request, id=None):
    eleve = get_object_or_404(Eleve, id=id) if id else None
    is_edit = eleve is not None

    if request.method == 'POST':
        form = EleveForm(request.POST, instance=eleve)

        if form.is_valid():
            with transaction.atomic():
                eleve = form.save()

                existing_allergy_ids = request.POST.getlist('allergies')
                custom_allergy_names = request.POST.getlist('custom_allergies')

                new_allergies = []

                if existing_allergy_ids:
                    existing_allergies = Allergie.objects.filter(id__in=existing_allergy_ids)
                    new_allergies.extend(existing_allergies)

                for name in custom_allergy_names:
                    name = name.strip()
                    if not name:
                        continue
                    allergie, created = Allergie.objects.get_or_create(
                        libelle_allergie__iexact=name,
                        defaults={'libelle_allergie': name.capitalize()}
                    )
                    new_allergies.append(allergie)

                eleve.allergies.set(new_allergies)

                action = "modifié" if is_edit else "ajouté"
                
                action_type = ActionLog.ActionType.MODIFICATION if id else ActionLog.ActionType.CREATION
                log_action(
                    request,
                    eleve,
                    action_type,
                    f"{'Modification' if id else 'Création'} de l'élève - {eleve.prenom} {eleve.nom}"
                )
            return redirect('liste_eleves')

    else:
        form = EleveForm(instance=eleve)

    selected_allergies_json = json.dumps([
        {"id": a.id, "libelle_allergie": a.libelle_allergie}
        for a in (eleve.allergies.all() if eleve else [])
    ])

    context = {
        'form': form,
        'eleve': eleve,
        'is_edit': is_edit,
        'selected_allergies_json': selected_allergies_json,  
    }

    return render(request, 'students/addstudentinfo.html', context)


def home(request):
    today = timezone.now().date()
    menus = Menu.objects.filter(date_menu=today)

    context = {
        'menus': menus,
        'today': today,
    }
    return render(request, 'students/home.html', context)

def allergies_autocomplete(request):
    query = request.GET.get('term', '')
    allergies = Allergie.objects.filter(libelle_allergie__icontains=query)[:10]
    results = [{'id': allergie.id, 'label': allergie.libelle_allergie} for allergie in allergies]
    return JsonResponse(results, safe=False)

def supprimer_eleve(request, eleve_id):
    eleve = get_object_or_404(Eleve, id=eleve_id)
    
    if request.method == 'POST':
        nom_complet = f"{eleve.prenom} {eleve.nom}"
        eleve.delete()
        return redirect('liste_eleves')
    messages.error(request, "Suppression annulée.")
    return redirect('liste_eleves')