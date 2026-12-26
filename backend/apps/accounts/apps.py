from django.apps import AppConfig
from django.contrib.auth import SESSION_KEY
from django.db.models.signals import post_save
from django.utils import timezone


def revoke_inactive_sessions(sender, instance, raw, update_fields, using, created, **kwargs):
    if created or raw or instance.is_active or (update_fields is not None and "is_active" not in update_fields):
        return

    # ModelBackend refuses an inactive user, but reactivation can revive a DB
    # session unless it is deleted. Only scan on a lock, never on each request.
    from django.contrib.sessions.models import Session
    from .models import PendingRegistration

    if update_fields and "is_active" in update_fields:
        PendingRegistration.objects.using(using).filter(user_id=instance.pk).delete()

    sessions = Session.objects.using(using).filter(expire_date__gt=timezone.now())
    owner = str(instance.pk)
    keys = [
        row.pk for row in sessions.only("session_key", "session_data").iterator()
        if row.get_decoded().get(SESSION_KEY) == owner
    ]
    if keys:
        sessions.filter(pk__in=keys).delete()


class AccountsConfig(AppConfig):
    name = "apps.accounts"
    verbose_name = "Tài khoản"

    def ready(self):
        post_save.connect(
            revoke_inactive_sessions,
            sender="auth.User",
            dispatch_uid="accounts.revoke_inactive_sessions",
        )
