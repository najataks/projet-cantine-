from decimal import Decimal
from django.http import JsonResponse
from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.utils import timezone
from datetime import datetime
from django.shortcuts import render, redirect
from django.contrib.auth.decorators import login_required
from django.db.models import Sum, Q
from .models import Paiement, Depense, FluxFinancier
from students.models import Eleve
from parents.models import Parent
from orders.models import CommandeRepas
from .forms import PaiementForm, DepenseForm
from django.db.models import Sum, F, FloatField
from django.db.models.functions import Coalesce


def get_current_balance():
    income = Paiement.objects.aggregate(total=Sum('montant'))['total'] or Decimal('0.00')
    expenses = Depense.objects.aggregate(total=Sum('montant'))['total'] or Decimal('0.00')
    return income - expenses


def get_payments_by_mode():
    return {
        'cash': Paiement.objects.filter(mode='cash').aggregate(total=Sum('montant'))['total'] or Decimal('0.00'),
        'card': Paiement.objects.filter(mode='card').aggregate(total=Sum('montant'))['total'] or Decimal('0.00'),
        'transfer': Paiement.objects.filter(mode='transfer').aggregate(total=Sum('montant'))['total'] or Decimal('0.00'),
    }


def get_expenses_by_category():
    categories = dict(Depense.CATEGORIE_CHOICES)
    result = {}
    for code, name in categories.items():
        total = Depense.objects.filter(categorie=code).aggregate(total=Sum('montant'))['total'] or Decimal('0.00')
        result[name] = total
    return result


def get_monthly_summary(year=None):
    year = year or timezone.now().year
    summary = []

    for month in range(1, 13):
        start_date = timezone.datetime(year, month, 1).date()
        if month == 12:
            end_date = timezone.datetime(year + 1, 1, 1).date()
        else:
            end_date = timezone.datetime(year, month + 1, 1).date()

        income = Paiement.objects.filter(
            date__gte=start_date,
            date__lt=end_date
        ).aggregate(total=Sum('montant'))['total'] or Decimal('0.00')

        expenses = Depense.objects.filter(
            date__gte=start_date,
            date__lt=end_date
        ).aggregate(total=Sum('montant'))['total'] or Decimal('0.00')

        summary.append({
            'month': month,
            'month_name': start_date.strftime('%B'),
            'income': income,
            'expenses': expenses,
            'balance': income - expenses,
        })

    return summary


def monthly_summary(request):
    year = int(request.GET.get('year', timezone.now().year))
    
    monthly_data = get_monthly_summary(year=year)
    
    total_income = sum(item['income'] for item in monthly_data)
    total_expenses = sum(item['expenses'] for item in monthly_data)
    total_balance = total_income - total_expenses

    years_paiements = Paiement.objects.dates('date', 'year').values_list('date__year', flat=True).distinct()
    years_depenses = Depense.objects.dates('date', 'year').values_list('date__year', flat=True).distinct()
    years_with_data = sorted(set(list(years_paiements) + list(years_depenses)), reverse=True)

    context = {
        'monthly_data': monthly_data,
        'current_year': year,
        'years_with_data': years_with_data,
        'total_income': total_income,
        'total_expenses': total_expenses,
        'total_balance': total_balance,
        'page_title': f'Récapitulatif Mensuel - {year}',
    }
    return render(request, 'finance/monthly_summary.html', context)


def finance_dashboard(request):
    today = timezone.now().date()

    # Solde global
    balance = get_current_balance()

    income_today = Paiement.objects.filter(date=today).aggregate(total=Sum('montant'))['total'] or Decimal('0.00')
    expenses_today = Depense.objects.filter(date=today).aggregate(total=Sum('montant'))['total'] or Decimal('0.00')
    monthly_data = get_monthly_summary(year=today.year)[-6:]

    payments_by_mode = get_payments_by_mode()
    expenses_by_cat = get_expenses_by_category()

    context = {
        'balance': balance,
        'income_today': income_today,
        'expenses_today': expenses_today,
        'monthly_data': monthly_data,
        'payments_by_mode': payments_by_mode,
        'expenses_by_cat': expenses_by_cat,
        'page_title': 'Tableau de Bord Financier',
    }
    return render(request, 'finance/dashboard.html', context)


def paiement_list(request):
    paiements = Paiement.objects.all().select_related('parent', 'eleve').order_by('-date')

    context = {
        'paiements': paiements,
        'page_title': 'Liste des Paiements',
        'add_url': 'paiement_create',
    }
    return render(request, 'finance/paiement_list.html', context)


def paiement_form(request, pk=None):
    """
    Vue unique pour créer OU modifier un paiement
    - si pk est fourni → modification
    - sinon → création
    """
    if pk is not None:
        # Mode modification
        paiement = get_object_or_404(Paiement, pk=pk)
        page_title = 'Modifier le paiement'
        submit_text = 'Mettre à jour'
    else:
        # Mode création
        paiement = None
        page_title = 'Nouveau Paiement'
        submit_text = 'Enregistrer le paiement'

    if request.method == 'POST':
        # On lie le formulaire soit à l'instance existante, soit à rien (création)
        form = PaiementForm(request.POST, instance=paiement)
        
        if form.is_valid():
            form.save()  # crée ou met à jour selon le cas
            return redirect('paiement_list')
            
    else:
        # GET : on pré-remplit le formulaire si modification
        form = PaiementForm(instance=paiement)

    context = {
        'form': form,
        'page_title': page_title,
        'submit_text': submit_text,
        'is_update': pk is not None,  # utile pour personnaliser le template si besoin
    }
    
    return render(request, 'finance/paiementform.html', context)

def depense_list(request):
    depenses = Depense.objects.all().order_by('-date')

    context = {
        'depenses': depenses,
        'page_title': 'Liste des Dépenses',
        'add_url': 'depense_create',
    }
    return render(request, 'finance/depense_list.html', context)


def depense_create(request, pk=None):
    """
    Vue unique pour créer OU modifier une dépense
    """
    if pk:
        depense = get_object_or_404(Depense, pk=pk)
        page_title = 'Modifier la Dépense'
        submit_text = 'Mettre à jour la dépense'
    else:
        depense = None
        page_title = 'Nouvelle Dépense'
        submit_text = 'Enregistrer la dépense'

    if request.method == 'POST':
        form = DepenseForm(request.POST, instance=depense)
        if form.is_valid():
            form.save()
            return redirect('depense_list')
    else:
        form = DepenseForm(instance=depense)

    context = {
        'form': form,
        'page_title': page_title,
        'submit_text': submit_text,
    }
    return render(request, 'finance/form.html', context)

def get_eleves_by_parent(request):
    parent_id = request.GET.get('parent_id')
    
    if not parent_id:
        return JsonResponse([], safe=False)

    try:
        parent_id = int(parent_id)
        parent = Parent.objects.get(id=parent_id)
        eleves = parent.enfants.all().values('id', 'prenom', 'nom')
        data = list(eleves)
        return JsonResponse(data, safe=False)
    except (ValueError, Parent.DoesNotExist):
        return JsonResponse([], safe=False)

def parent_autocomplete(request):
    q = request.GET.get('q', '').strip()
    
    if len(q) < 2:
        return JsonResponse([], safe=False)

    parents = Parent.objects.filter(
        Q(prenom__icontains=q) | Q(nom__icontains=q)
    ).distinct()[:10]

    data = [
        {
            "id": p.id,
            "prenom": p.prenom,
            "nom": p.nom,
        }
        for p in parents
    ]

    return JsonResponse(data, safe=False)


def unpaid_parents_list(request):
    parents_with_unpaid = []
    total_unpaid = 0.0

    for parent in Parent.objects.all():
        repas_orders = CommandeRepas.objects.filter(
            commande__eleve__in=parent.enfants.all(),
            commande__statut_service='servie'
        )
        
        consumed = 0.0
        for repas_order in repas_orders:
            consumed += float(repas_order.repas.prix)  # 1 repas = 1 prix

        payments = Paiement.objects.filter(parent=parent)
        paid = sum(float(p.montant) for p in payments) if payments.exists() else 0.0

        unpaid = consumed - paid

        if unpaid > 0:
            noms_enfants = ", ".join([f"{e.prenom} {e.nom}" for e in parent.enfants.all()])
            
            parents_with_unpaid.append({
                'prenom': parent.prenom,
                'nom': parent.nom,
                'telephone': parent.telephone or '—',
                'email': parent.email,
                'enfants_noms': noms_enfants,  
                'enfants_count': parent.enfants.count(),  
                'enfants': parent.enfants,
                'unpaid_amount': unpaid,
            })
            total_unpaid += unpaid

    context = {
        'parents_with_unpaid': parents_with_unpaid,
        'total_unpaid': total_unpaid,
    }
    return render(request, 'finance/unpaid_parents.html', context)