from accounts.models import Notification

def notification_context(request):
    if request.user.is_authenticated:
        unread_count = request.user.notifications.filter(is_read=False).count()
        recent = request.user.notifications.all()[:5]
        return {
            'unread_notifs_count': unread_count,
            'recent_notifications': recent
        }
    return {
        'unread_notifs_count': 0,
        'recent_notifications': []
    }
