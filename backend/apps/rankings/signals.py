"""Rebuild within the transaction which publishes the official result."""

from django.db.models.signals import post_delete, post_save
from django.dispatch import receiver

from apps.contests.models import Contest, Entry
from apps.submissions.models import Submission

from .models import RatingPolicy
from .services import rebuild_ratings


@receiver(post_save, sender=Contest)
def contest_changed(sender, instance, raw, created, update_fields, **kwargs):
    if raw or instance.owner_id or (created and not instance.finalized):
        return
    relevant = {"published", "finalized", "finalized_at", "rated", "end", "team_mode", "cancellation_reason"}
    if update_fields is None or relevant.intersection(update_fields):
        if instance.rated or not created:
            rebuild_ratings()


@receiver(post_save, sender=RatingPolicy)
@receiver(post_delete, sender=RatingPolicy)
@receiver(post_save, sender=Entry)
@receiver(post_save, sender=Submission)
def result_changed(sender, instance, raw=False, **kwargs):
    if raw:
        return
    if sender is RatingPolicy:
        # Moving a policy to an upcoming contest also changes the old contest's eligibility.
        rebuild_ratings()
        return
    if sender is Submission:
        if instance.preview or not instance.entry_id or not instance.current_id:
            return
        contests = Contest.objects.filter(entries__id=instance.entry_id, entries__virtual=False)
    else:
        if sender is Entry and instance.virtual:
            return
        contests = Contest.objects.filter(pk=instance.contest_id)
    if contests.filter(finalized=True, rated=True, team_mode=False).exists():
        rebuild_ratings()
