from django.http import JsonResponse
from django.shortcuts import get_object_or_404, render, redirect
from django.forms import modelformset_factory
from django.contrib import messages
from decimal import Decimal
from .forms import MenuForm, RepasForm
from .models import Menu, TableNutrition, Repas
from django.views.decorators.http import require_POST
import json

def repas_create(request, pk=None):
    repas = get_object_or_404(Repas, pk=pk) if pk else None
    is_edit = repas is not None

    if request.method == 'POST':
        nom_repas = request.POST.get('nom_repas')
        prix = request.POST.get('prix')
        calories = request.POST.get('calories')
        proteines = request.POST.get('proteines')
        lipides = request.POST.get('lipides')
        glucides = request.POST.get('glucides')

        if nom_repas and prix and calories and proteines and lipides and glucides:
            if not is_edit:
                if TableNutrition.objects.filter(nom_repas__iexact=nom_repas.strip()).exists():
                    messages.error(request, "Un repas avec ce nom existe déjà. Veuillez choisir un nom différent.")
                    # On remet les valeurs pour que l'utilisateur ne perde pas ce qu'il a tapé
                    context = {
                        'repas': repas,
                        'is_edit': is_edit,
                        'nom_repas': nom_repas,
                        'prix': prix,
                        'calories': calories,
                        'proteines': proteines,
                        'lipides': lipides,
                        'glucides': glucides,
                    }
                    return render(request, 'menu/addmeal.html', context)
                
            if not is_edit:
                nutrition = TableNutrition.objects.create(
                    nom_repas=nom_repas,
                    calories=int(calories),
                    proteines=float(proteines),
                    lipides=float(lipides),
                    glucides=float(glucides)
                )
                Repas.objects.create(prix=float(prix), nutrition=nutrition)
            else:
                nutrition = repas.nutrition  
                nutrition.nom_repas = nom_repas
                nutrition.calories = int(calories)
                nutrition.proteines = float(proteines)
                nutrition.lipides = float(lipides)
                nutrition.glucides = float(glucides)
                nutrition.save()
                
                repas.prix = float(prix)
                repas.save()
            
            return redirect('repas_list')
        else:
            messages.error(request, "Veuillez remplir tous les champs obligatoires.")

    context = {
        'repas': repas,
        'is_edit': is_edit,
        'nom_repas': repas.nutrition.nom_repas if repas else '',
        'prix': repas.prix if repas else '',
        'calories': repas.nutrition.calories if repas else '',
        'proteines': repas.nutrition.proteines if repas else '',
        'lipides': repas.nutrition.lipides if repas else '',
        'glucides': repas.nutrition.glucides if repas else '',
    }
    return render(request, 'menu/addmeal.html', context)

def menu_create(request, id=None):
    menu = None
    is_edit = False

    if id:
        menu = get_object_or_404(Menu, id=id)
        is_edit = True
    if request.method == 'POST':
        date_menu = request.POST.get('date_menu')
        type_menu = request.POST.get('type_menu')
        selected_repas_ids = request.POST.getlist('repas')

        if not date_menu or not type_menu:
            messages.error(request, "La date et le type de menu sont obligatoires.")
        elif not selected_repas_ids:
            messages.error(request, "Veuillez sélectionner au moins un plat.")
        else:
            if not is_edit:
                menu = Menu.objects.create(
                    date_menu=date_menu,
                    type_menu=type_menu
                )
            else:
                menu.date_menu = date_menu
                menu.type_menu = type_menu
                menu.save()
            menu.repas.set(selected_repas_ids)

            return redirect('menus')

    selected_repas = menu.repas.all() if menu else []
    selected_repas_data = json.dumps([
        {"id": repas.id, "nom": repas.nutrition.nom_repas}
        for repas in selected_repas
    ])

    context = {
        'is_edit': is_edit,
        'date_menu': menu.date_menu if menu else '',
        'type_menu': menu.type_menu if menu else '',
        'selected_repas_data': selected_repas_data,  # Critical for showing chips on edit
        'all_repas': Repas.objects.select_related('nutrition').all(),
    }
    return render(request, 'menu/addmenu.html', context)

def repas_list(request):
    repas_list = Repas.objects.select_related('nutrition').all()
    return render(request, 'menu/mealslist.html', {'repas_list': repas_list})

def menu_list(request):
    menus = Menu.objects.all().order_by('-date_menu')  
    return render(request, 'menu/menulist.html', {
        'menus': menus
    })
  

def delete_menu(request,id):
    menu = get_object_or_404(Menu, id=id)
    menu.delete()
    return redirect('menus')

def repas_autocomplete(request):
    query = request.GET.get('term', '')
    repas = Repas.objects.filter(
        nutrition__nom_repas__icontains=query
    ).select_related('nutrition')[:10]
    results = [{'id': r.id, 'label': f"{r.nutrition.nom_repas} ({r.prix} dhs)"} for r in repas]
    return JsonResponse(results, safe=False)

def repas_delete(request, pk):
    repas = get_object_or_404(Repas, pk=pk)
    if request.method == 'POST':
        repas.delete()
        return redirect('repas_list')
    return render(request, 'repas_confirm_delete.html', {'repas': repas})

