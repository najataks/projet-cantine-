from orders.models import ActionLog
from django.contrib.contenttypes.models import ContentType


def log_action(
    request,
    obj,
    action_type,
    description="",
    extra_repr=None
):
    """
    Enregistre une action dans l'historique
    
    Exemple d'utilisation:
    log_action(request, eleve, ActionLog.ActionType.MODIFICATION, "Ajout allergie arachide")
    """
    if not obj:
        return

    user = request.user if request and request.user.is_authenticated else None
    
    try:
        ip = request.META.get('HTTP_X_FORWARDED_FOR', request.META.get('REMOTE_ADDR', ''))
        if ',' in ip:
            ip = ip.split(',')[0].strip()
    except:
        ip = None

    object_repr = extra_repr or str(obj)
    if len(object_repr) > 190:
        object_repr = object_repr[:187] + "..."

    ActionLog.objects.create(
        user=user,
        action_type=action_type,
        content_type=ContentType.objects.get_for_model(obj),
        object_id=obj.pk,
        object_repr=object_repr,
        description=description or "",
        ip_address=ip
    )