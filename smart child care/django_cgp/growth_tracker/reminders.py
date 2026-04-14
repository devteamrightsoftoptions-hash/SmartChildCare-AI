import logging
from collections import defaultdict
import math
from datetime import timedelta

from django.conf import settings
from django.core.mail import EmailMultiAlternatives
from django.template.loader import render_to_string
from django.utils import timezone

from .models import Child, ChildVaccinationRecord
from .vaccine_service import VaccineService

logger = logging.getLogger(__name__)


def _ensure_vaccine_records_for_children(children_qs, window_end, days_ahead):
    for child in children_qs.only('id', 'dob', 'user_id').iterator():
        age_days = (window_end - child.dob).days
        max_months = max(0, int(math.ceil(age_days / 30)))  # schedule uses ~30-day months
        VaccineService.ensure_child_vaccine_records(child, max_age_months=min(72, max_months))
        VaccineService.update_vaccine_status(child, upcoming_days=days_ahead)


def _group_records_by_child(records, today):
    by_child = defaultdict(lambda: {"upcoming": [], "overdue": []})

    for record in sorted(records, key=lambda r: (r.child.child_name, r.scheduled_date)):
        item = {
            "vaccine_name": record.vaccine_schedule.vaccine_name,
            "description": (record.vaccine_schedule.description or "").strip(),
            "due_date": record.scheduled_date.strftime("%b %d, %Y"),
        }

        if record.scheduled_date >= today:
            delta = (record.scheduled_date - today).days
            item["when_text"] = "today" if delta == 0 else f"in {delta} day{'s' if delta != 1 else ''}"
            by_child[record.child.child_name]["upcoming"].append(item)
        else:
            days_overdue = (today - record.scheduled_date).days
            item["overdue_text"] = f"{days_overdue} day{'s' if days_overdue != 1 else ''} overdue"
            by_child[record.child.child_name]["overdue"].append(item)

    children = []
    for child_name in sorted(by_child.keys()):
        upcoming_items = by_child[child_name]["upcoming"]
        overdue_items = by_child[child_name]["overdue"]
        children.append({
            "child_name": child_name,
            "upcoming_items": upcoming_items,
            "overdue_items": overdue_items,
            "counts": {
                "upcoming": len(upcoming_items),
                "overdue": len(overdue_items),
            },
        })

    return children


def send_vaccine_reminder_email_for_user(user, days_ahead=10, include_overdue=True, child_ids=None):
    """
    Send a reminder email for a single user (optionally restricted to specific children).

    Returns a dict:
      - sent (bool)
      - email (str|None)
      - records_upcoming (int)
      - records_overdue (int)
      - error (str|None)
    """
    today = timezone.localdate()
    window_end = today + timedelta(days=days_ahead)

    children_qs = Child.objects.filter(user=user, user__is_active=True)
    if child_ids:
        children_qs = children_qs.filter(id__in=child_ids)

    _ensure_vaccine_records_for_children(children_qs, window_end, days_ahead)

    base_qs = ChildVaccinationRecord.objects.filter(
        child__user=user,
        child__user__is_active=True,
    )
    if child_ids:
        base_qs = base_qs.filter(child_id__in=child_ids)

    upcoming_qs = base_qs.filter(
        scheduled_date__gte=today,
        scheduled_date__lte=window_end,
    ).exclude(status__in=['administered', 'skipped', 'contraindicated'])

    overdue_qs = ChildVaccinationRecord.objects.none()
    if include_overdue:
        overdue_qs = base_qs.filter(
            scheduled_date__lt=today,
            status='overdue',
        )

    upcoming_count = upcoming_qs.count()
    overdue_count = overdue_qs.count() if include_overdue else 0

    if upcoming_count == 0 and overdue_count == 0:
        return {
            'sent': False,
            'email': user.email or None,
            'records_upcoming': 0,
            'records_overdue': 0,
            'error': None,
        }

    if not user.email:
        return {
            'sent': False,
            'email': None,
            'records_upcoming': upcoming_count,
            'records_overdue': overdue_count,
            'error': 'User email is missing.',
        }

    display_name = user.first_name or user.get_full_name() or user.username
    subject = (
        f"Upcoming ({days_ahead} days) vaccination reminder - {today:%b %d, %Y}"
        if not include_overdue
        else f"Upcoming ({days_ahead} days) vaccination reminder + overdue - {today:%b %d, %Y}"
    )

    records = list(upcoming_qs) + list(overdue_qs)
    children = _group_records_by_child(records, today)

    context = {
        "display_name": display_name,
        "days_ahead": days_ahead,
        "include_overdue": include_overdue,
        "children": children,
        "summary": {
            "upcoming_count": upcoming_count,
            "overdue_count": overdue_count,
        },
    }

    text_message = render_to_string("emails/vaccine_reminder.txt", context)
    html_message = render_to_string("emails/vaccine_reminder.html", context)

    try:
        email = EmailMultiAlternatives(
            subject,
            text_message,
            settings.DEFAULT_FROM_EMAIL,
            [user.email],
        )
        email.attach_alternative(html_message, "text/html")
        email.send()
        logger.info("Sent vaccine reminder to %s for %d records.", user.email, len(records))
        return {
            'sent': True,
            'email': user.email,
            'records_upcoming': upcoming_count,
            'records_overdue': overdue_count,
            'error': None,
        }
    except Exception as exc:
        logger.exception("Error sending vaccine reminder to %s", user.email)
        return {
            'sent': False,
            'email': user.email,
            'records_upcoming': upcoming_count,
            'records_overdue': overdue_count,
            'error': f"{exc.__class__.__name__}: {exc}",
        }


def send_vaccine_reminder_emails(days_ahead=7, include_overdue=True):
    """Send reminder emails for upcoming (and optionally overdue) vaccinations."""
    today = timezone.localdate()
    window_end = today + timedelta(days=days_ahead)

    if settings.EMAIL_BACKEND == 'django.core.mail.backends.smtp.EmailBackend':
        if not settings.EMAIL_HOST_USER or not settings.EMAIL_HOST_PASSWORD:
            raise RuntimeError(
                "SMTP email backend is enabled but EMAIL_HOST_USER/EMAIL_HOST_PASSWORD are not set. "
                "Set them in your .env and restart the server."
            )

    # Ensure records exist for vaccines in the reminder window (so "upcoming" mails actually have data)
    _ensure_vaccine_records_for_children(
        Child.objects.filter(user__is_active=True),
        window_end,
        days_ahead,
    )

    upcoming_qs = ChildVaccinationRecord.objects.filter(
        child__user__is_active=True,
        scheduled_date__gte=today,
        scheduled_date__lte=window_end,
    ).exclude(status__in=['administered', 'skipped', 'contraindicated'])

    overdue_qs = ChildVaccinationRecord.objects.none()
    if include_overdue:
        overdue_qs = ChildVaccinationRecord.objects.filter(
            child__user__is_active=True,
            scheduled_date__lt=today,
            status='overdue'
        )

    upcoming_count = upcoming_qs.count()
    overdue_count = overdue_qs.count() if include_overdue else 0

    records = list(upcoming_qs) + list(overdue_qs)
    if not records:
        logger.info("No vaccine records found for reminders in the next %s days.", days_ahead)
        return {
            'users_notified': 0,
            'emails_sent': 0,
            'errors': [],
            'records_upcoming': upcoming_count,
            'records_overdue': overdue_count,
        }

    grouped = defaultdict(list)
    for record in records:
        grouped[record.child.user].append(record)

    sent = 0
    errors = []
    for user, recs in grouped.items():
        if not user.email:
            logger.warning("Skipping vaccine reminder for user %s because email is missing.", user.username)
            continue

        display_name = user.first_name or user.get_full_name() or user.username
        subject = (
            f"Upcoming ({days_ahead} days) vaccination reminder - {today:%b %d, %Y}"
            if not include_overdue
            else f"Upcoming ({days_ahead} days) vaccination reminder + overdue - {today:%b %d, %Y}"
        )

        children = _group_records_by_child(recs, today)

        context = {
            "display_name": display_name,
            "days_ahead": days_ahead,
            "include_overdue": include_overdue,
            "children": children,
            "summary": {
                "upcoming_count": sum(c["counts"]["upcoming"] for c in children),
                "overdue_count": sum(c["counts"]["overdue"] for c in children),
            },
        }

        text_message = render_to_string("emails/vaccine_reminder.txt", context)
        html_message = render_to_string("emails/vaccine_reminder.html", context)
        try:
            email = EmailMultiAlternatives(
                subject,
                text_message,
                settings.DEFAULT_FROM_EMAIL,
                [user.email]
            )
            email.attach_alternative(html_message, "text/html")
            email.send()
            sent += 1
            logger.info("Sent vaccine reminder to %s for %d records.", user.email, len(recs))
        except Exception as exc:
            logger.exception("Error sending vaccine reminder to %s", user.email)
            errors.append(f"{user.email}: {exc.__class__.__name__}: {exc}")

    return {
        'users_notified': len(grouped),
        'emails_sent': sent,
        'errors': errors,
        'records_upcoming': upcoming_count,
        'records_overdue': overdue_count,
    }
