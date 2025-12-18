from django.contrib.auth.models import Permission

def assign_permissions(strategy, user=None, is_new=False, *args, **kwargs):
    if not user or not is_new:
        return
    
    perms = Permission.objects.filter(codename__in=[
        "view_book",
        "view_author",
        "view_genre",
        "view_language",
        "view_collectedbook",
        "view_personalcomment",
        "add_collectedbook",
        "add_personalcomment",
        "change_personalcomment",
        "delete_collectedbook",
        "delete_personalcomment"
    ])

    if perms.exists():
        user.user_permissions.add(*perms)