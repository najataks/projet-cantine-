from django.shortcuts import render
from django.contrib.auth.views import LoginView
from django.urls import reverse, reverse_lazy
from menu.models import Menu
from django.utils import timezone
from datetime import timedelta
from django.shortcuts import render, redirect
from django.contrib.auth.decorators import login_required
from django.utils import timezone
from datetime import timedelta
from django.http import HttpResponseForbidden
from django.db.models import Sum, F
from decimal import Decimal
from finance.models import Paiement
from . models import Parent
from django.contrib import messages
from orders.models import Commande,CommandeRepas
from students.models import Eleve

class CustomLoginView(LoginView):
    template_name = 'registration/login.html'

    def get_success_url(self):
        if hasattr(self.request.user, 'parent'):
            return reverse_lazy('parent_home')  # or 'parent_home' — whatever your name is
        else:
            return reverse_lazy('home')  # or '/admin/'


@login_required
def parent_home(request):
    if not hasattr(request.user, 'parent'):
        return HttpResponseForbidden("Accès refusé")

    parent = request.user.parent
    enfants = parent.enfants.all()

    today = timezone.now().date()

    # Menus 
    menu_du_jour = Menu.objects.filter(date_menu=today).first()
    prochains_menus = Menu.objects.filter(
        date_menu__gt=today,
        date_menu__lte=today + timedelta(days=7)
    ).order_by('date_menu')

    commandes_recentes = Commande.objects.filter(
        eleve__in=enfants
    ).prefetch_related('commanderepas_set__repas__nutrition').order_by('-date_commande')[:3]

    for commande in commandes_recentes:
        total = sum(cr.quantite * cr.repas.prix for cr in commande.commanderepas_set.all())
        commande.total_price = total

    paiements_recents = parent.paiements.all().order_by('-date')[:3]

    total_commandes = Decimal('0.00')
    for enfant in enfants:
        commandes_enfant = Commande.objects.filter(
            eleve=enfant,
            statut_service='servie'
        )
        for cmd in commandes_enfant:
            cmd_total = sum(cr.quantite * cr.repas.prix for cr in cmd.commanderepas_set.all())
            total_commandes += cmd_total

    total_paye = parent.paiements.aggregate(total=Sum('montant'))['total'] or Decimal('0.00')
    solde = total_commandes - total_paye
    statut_compte = "À jour" if solde <= Decimal('0.00') else "Impayé"
    statut_classe = "success" if solde <= Decimal('0.00') else "danger"

    context = {
        'parent': parent,
        'enfants': enfants,
        'today': timezone.now(),
        'menu_du_jour': menu_du_jour,
        'prochains_menus': prochains_menus,
        'commandes_recentes': commandes_recentes,
        'paiements_recents': paiements_recents,
        'total_commandes': total_commandes,
        'total_paye': total_paye,
        'solde': solde,
        'statut_compte': statut_compte,
        'statut_classe': statut_classe,
    }
    return render(request, 'parents/homeparents.html', context)


def repas_consommes(request):
    if not hasattr(request.user, 'parent'):
        return HttpResponseForbidden("Accès refusé")

    parent = request.user.parent
    enfants = parent.enfants.all()

    commandes = Commande.objects.filter(
        eleve__in=enfants
    ).prefetch_related(
        'commanderepas_set__repas__nutrition'
    ).order_by('-date_commande')

    for commande in commandes:
        total = sum(cr.quantite * cr.repas.prix for cr in commande.commanderepas_set.all())
        commande.total_price = total

    context = {
        'parent': parent,
        'enfants': enfants,
        'commandes': commandes,
    }
    return render(request, 'parents/repas_consommes.html', context)

def commander_menu_parent(request):
    today = timezone.now().date()
    menus = Menu.objects.filter(date_menu=today).order_by('type_menu')
    enfants = request.user.parent.enfants.all()

    if request.method == "POST":
        for enfant in enfants:
            if request.POST.get(f"selectionner_{enfant.id}"):
                menu_id = request.POST.get(f"menu_{enfant.id}")
                if menu_id:
                    try:
                        menu = Menu.objects.get(id=menu_id, date_menu=today)
                        
                        commande = Commande.objects.create(
                            eleve=enfant,
                            date_commande=today,
                            heure_commande=timezone.now().time(),
                            statut_service='Non servie',
                            commandee_par_parent=True  # ← THIS LINE MAKES PURPLE BOX APPEAR
                        )
                        
                        # Create CommandeRepas entries
                        for repas in menu.repas.all():
                            CommandeRepas.objects.create(
                                commande=commande, 
                                repas=repas, 
                                quantite=1
                            )
                    except Menu.DoesNotExist:
                        messages.error(request, f"Le menu sélectionné pour {enfant.prenom} n'est plus disponible.")
                else:
                    messages.warning(request, f"Aucun menu sélectionné pour {enfant.prenom} {enfant.nom}.")

        return redirect('parent_home')

    context = {
        'menus_du_jour': menus,
        'enfants': enfants,
        'parent': request.user.parent,
        'today': today,
    }
    return render(request, 'parents/commander_menu_parent.html', context)

def historique_paiements_complet(request):
    parent = request.user.parent
    all_paiements = parent.paiements.all().order_by('-date')
    total_paye = parent.paiements.aggregate(total=Sum('montant'))['total'] or Decimal('0.00')
    return render(request, 'parents/historique_paiements_complet.html', {
        'all_paiements': all_paiements,
        'total_paye': total_paye,
        'parent': parent
    })

def historique_commandes_complet(request):
    if not hasattr(request.user, 'parent'):
        return HttpResponseForbidden("Accès refusé")

    parent = request.user.parent
    enfants = parent.enfants.all()
    
    all_commandes = Commande.objects.filter(
        eleve__in=enfants
    ).select_related('eleve').prefetch_related('commanderepas_set__repas__nutrition').order_by('-date_commande')
    
    for commande in all_commandes:
        total = sum(cr.quantite * cr.repas.prix for cr in commande.commanderepas_set.all())
        commande.total_price = total

    context = {
        'all_commandes': all_commandes,
        'parent': parent,
    }
    return render(request, 'parents/historique_commandes_complet.html', context)

