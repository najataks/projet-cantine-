from django.shortcuts import get_object_or_404, render, redirect
from django.contrib import messages
from django.utils import timezone
from .forms import CommandeForm, HistoriqueFilterForm
from .models import Commande, CommandeRepas
from menu.models import Menu, Repas,TableNutrition
from students.models import Eleve
from django.http import JsonResponse
from django.views.decorators.http import require_GET
from students.models import Eleve
from django.db.models import Q 
from django.utils import timezone
from django.db.models import Sum, F
# utils.py  ou  dans models.py ou dans un fichier dédié
from orders.models import ActionLog
from django.contrib.contenttypes.models import ContentType
from django.utils.html import escape
from .utils import log_action
from django.core.paginator import Paginator

def search_eleves(request):
    query = request.GET.get('q', '').strip()
    
    if len(query) < 2:
        return JsonResponse([], safe=False)
    
    eleves = Eleve.objects.filter(
        Q(prenom__icontains=query) | Q(nom__icontains=query)
    ).prefetch_related('allergies')[:10]
    
    data = []
    for eleve in eleves:
        data.append({
            'id': eleve.id,
            'prenom': eleve.prenom,
            'nom': eleve.nom,
            'allergies': [allergie.libelle_allergie for allergie in eleve.allergies.all()]
        })
    
    return JsonResponse(data, safe=False)


def creer_commande(request):
    today = timezone.now().date()
    menus_du_jour = Menu.objects.filter(date_menu=today)
    
    commande_id = request.GET.get('edit')
    commande = Commande.objects.get(id=commande_id) if commande_id else None
    edit_mode = bool(commande)
    
    if request.method == 'POST':
        form = CommandeForm(request.POST, menus_du_jour=menus_du_jour)
        if form.is_valid():
            try:
                eleve_id = request.POST.get('eleve_id')
                if not eleve_id:
                    messages.error(request, "❌ Veuillez sélectionner un élève dans les suggestions")
                else:
                    eleve = Eleve.objects.get(id=eleve_id)
                    
                    now = timezone.now()
                    
                    if edit_mode and commande:
                        # MODE ÉDITION
                        commande.eleve = eleve
                        commande.statut_service = form.cleaned_data['statut_service']
                        commande.heure_commande = now.time()
                        commande.save()
                        commande.commanderepas_set.all().delete()
                        
                        for repas in form.cleaned_data['menu'].repas.all():
                            CommandeRepas.objects.create(commande=commande, repas=repas, quantite=1)
                    else:
                        # MODE CRÉATION
                        commande = Commande.objects.create(
                            date_commande=today,
                            heure_commande=now.time(),
                            statut_service=form.cleaned_data['statut_service'],
                            eleve=eleve,
                        )
                        for repas in form.cleaned_data['menu'].repas.all():
                            CommandeRepas.objects.create(commande=commande, repas=repas, quantite=1)
                    
                    return redirect('liste_commandes')
                    
            except (Eleve.DoesNotExist, Commande.DoesNotExist):
                messages.error(request, "❌ Élève ou commande introuvable")
            except Exception as e:
                messages.error(request, f"❌ Erreur: {str(e)}")
    else:
        # GET : Form pré-rempli en édition
        if edit_mode and commande:
            initial_data = {
                'nom_eleve': f"{commande.eleve.prenom} {commande.eleve.nom}",
                'statut_service': commande.statut_service,
            }
            repas_ids = commande.commanderepas_set.values_list('repas_id', flat=True)
            today_menu = Menu.objects.filter(
                date_menu=today, repas__id__in=repas_ids
            ).distinct().first()
            if today_menu:
                initial_data['menu'] = today_menu.id
            
            form = CommandeForm(menus_du_jour=menus_du_jour, initial=initial_data)
        else:
            form = CommandeForm(menus_du_jour=menus_du_jour)
    
    current_time = timezone.now()
    context = {
        'form': form,
        'today': today,
        'current_time': current_time,
        'edit_mode': edit_mode,
        'commande': commande,  
    }
    return render(request, 'orders/creer_commande.html', context)


def liste_commandes(request):
    commandes = Commande.objects.select_related('eleve').prefetch_related(
        'commanderepas_set__repas__nutrition'
    ).order_by('-date_commande', '-heure_commande')
    
    commandes_list = []
    for commande in commandes:
        total = 0
        nutrition_totale = {'calories': 0, 'proteines': 0, 'lipides': 0, 'glucides': 0}
        repas_list = []
        
        for ligne in commande.commanderepas_set.all():
            repas = ligne.repas
            nutrition = repas.nutrition  
            
            prix_repas = float(repas.prix) * int(ligne.quantite)  
            total += prix_repas
            
            nutrition_repas = {
                'calories': nutrition.calories * int(ligne.quantite),      
                'proteines': nutrition.proteines * int(ligne.quantite),    
                'lipides': nutrition.lipides * int(ligne.quantite),        
                'glucides': nutrition.glucides * int(ligne.quantite),      
            }
            
            nutrition_totale['calories'] += nutrition_repas['calories']
            nutrition_totale['proteines'] += nutrition_repas['proteines']
            nutrition_totale['lipides'] += nutrition_repas['lipides']
            nutrition_totale['glucides'] += nutrition_repas['glucides']
            
            repas_list.append({
                'nom': nutrition.nom_repas,        
                'quantite': ligne.quantite,
                'prix': prix_repas,
                'nutrition': nutrition_repas
            })
        
        commandes_list.append({
            'commande': commande,
            'eleve_nom': f"{commande.eleve.prenom} {commande.eleve.nom}",
            'repas': repas_list,
            'total': total,
            'nutrition_totale': nutrition_totale
        })
    
    context = {'commandes': commandes_list}
    return render(request, 'orders/liste_commandes.html', context)

def supprimer_commande(request, id):
    commande = get_object_or_404(Commande, id=id)
    commande.delete()
    return redirect('liste_commandes')

def marquer_servie(request, commande_id):
    if request.method == 'POST':
        try:
            commande = Commande.objects.get(id=commande_id)
            commande.statut_service = 'servie'
            commande.save()
        except Commande.DoesNotExist:
            messages.error(request, "❌ Commande introuvable")
    return redirect('liste_commandes')

def top_plats_par_ca(request):
    # On récupère tous les repas avec leur CA total et nombre de fois commandé
    top_plats = (
        CommandeRepas.objects
        .values(
            'repas__nutrition__nom_repas',
            'repas__prix',
            'repas_id'
        )
        .annotate(
            quantite_totale=Sum('quantite'),
            chiffre_affaires=Sum(F('quantite') * F('repas__prix'))
        )
        .order_by('-chiffre_affaires')[:15]  # Top 15 par exemple
    )

    context = {
        'top_plats': top_plats,
        'titre_page': "Les plats les plus rentables (Chiffre d'affaires)"
    }
    return render(request, 'orders/top_plats.html', context)


def historique_actions(request):
    """
    Vue complète de l'historique avec django-simple-history
    Affiche les changements détaillés (champs modifiés + anciennes/nouvelles valeurs)
    """
    # Liste de tous les modèles historiques que tu veux afficher
    historical_models = [Eleve, Commande, Menu, Repas]  # ← ajoute tous tes modèles ici

    all_histories = []

    # On récupère l'historique de chaque modèle
    for model in historical_models:
        histories = model.history.all().select_related('history_user').order_by('-history_date')

        for history_entry in histories:
            # Détermine le type d'action en français
            if history_entry.history_type == '+':
                action_display = "Création"
            elif history_entry.history_type == '~':
                action_display = "Modification"
            elif history_entry.history_type == '-':
                action_display = "Suppression"
            else:
                action_display = "Action inconnue"

            # Récupère les changements si c'est une modification
            changes = []
            if history_entry.history_type == '~' and history_entry.prev_record:
                delta = history_entry.diff_against(history_entry.prev_record)
                for change in delta.changes:
                    changes.append({
                        'field': change.field,
                        'old': change.old if change.old is not None else "—",
                        'new': change.new if change.new is not None else "—"
                    })

            all_histories.append({
                'date': history_entry.history_date,
                'user': history_entry.history_user,
                'action': action_display,
                'object_str': str(history_entry.instance),  # ex: "Élève Mohammed Amine"
                'object_type': model._meta.verbose_name.capitalize(),  # ex: "Élève", "Commande"
                'changes': changes,
                'history_entry': history_entry,  # pour accès supplémentaire si besoin
                'user_display': (
                  history_entry.history_user.get_full_name()
                  if history_entry.history_user and history_entry.history_user.get_full_name()
                  else history_entry.history_user.username
                  if history_entry.history_user
                  else "Système"
),
            })

    # Tri global par date (les plus récentes d'abord)
    all_histories.sort(key=lambda x: x['date'], reverse=True)

    # Pagination
    paginator = Paginator(all_histories, 15)  # 15 entrées par page
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)

    context = {
        'page_obj': page_obj,
        'paginator': paginator,
        'is_paginated': page_obj.has_other_pages(),
        'total_actions': len(all_histories),
    }

    return render(request, 'orders/historique_actions.html', context)