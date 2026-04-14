from .models import VaccinationAlert, Child

def alert_counts(request):
    if request.user.is_authenticated:
        # Get all children for the current user
        children = Child.objects.filter(user=request.user)
        # Count unread alerts for these children
        unread_count = VaccinationAlert.objects.filter(
            child__in=children,
            is_read=False,
            is_resolved=False
        ).count()
        return {
            'unread_alert_count': unread_count,
            'navbar_children': children,
            'first_child': children.first()
        }
    return {'unread_alert_count': 0}
