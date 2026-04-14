from django.core.management.base import BaseCommand
from django.conf import settings

from growth_tracker.reminders import send_vaccine_reminder_emails


class Command(BaseCommand):
    help = "Send vaccine reminder emails for upcoming or overdue doses."

    def add_arguments(self, parser):
        parser.add_argument(
            '--days',
            type=int,
            default=10,
            help='Number of days ahead to include in the reminder window.',
        )
        parser.add_argument(
            '--include-overdue',
            action='store_true',
            help='Include overdue vaccines in the email (in addition to upcoming).',
        )
        parser.add_argument(
            '--upcoming-only',
            action='store_true',
            help='Send only upcoming reminders (exclude overdue).',
        )
        parser.add_argument(
            '--dry-run',
            action='store_true',
            help='Compute counts but do not send emails.',
        )

    def handle(self, *args, **options):
        if settings.EMAIL_BACKEND == 'django.core.mail.backends.console.EmailBackend':
            self.stderr.write(self.style.WARNING(
                "EMAIL_BACKEND is set to console backend; emails will be printed to the server console, not sent."
            ))
        if settings.EMAIL_BACKEND == 'django.core.mail.backends.smtp.EmailBackend':
            if not settings.EMAIL_HOST_USER or not settings.EMAIL_HOST_PASSWORD:
                self.stderr.write(self.style.ERROR(
                    "SMTP backend is enabled but EMAIL_HOST_USER/EMAIL_HOST_PASSWORD are missing. "
                    "Set them in `.env` and restart the server."
                ))
                return

        days = options['days']
        include_overdue = True if not options.get('upcoming_only', False) else False
        if options.get('include_overdue', False):
            include_overdue = True

        if options.get('dry_run', False):
            result = send_vaccine_reminder_emails(days_ahead=days, include_overdue=include_overdue)
            self.stdout.write(self.style.WARNING("Dry run enabled: no emails sent."))
            self.stdout.write(
                f"records_upcoming={result.get('records_upcoming', 0)}, records_overdue={result.get('records_overdue', 0)}"
            )
            return

        result = send_vaccine_reminder_emails(days_ahead=days, include_overdue=include_overdue)

        users = result['users_notified']
        emails = result['emails_sent']
        upcoming = result.get('records_upcoming', 0)
        overdue = result.get('records_overdue', 0)
        self.stdout.write(self.style.SUCCESS(
            f"records_upcoming={upcoming}, records_overdue={overdue}, users_notified={users}, emails_dispatched={emails}"
        ))

        if result['errors']:
            self.stderr.write(self.style.ERROR('Errors while sending emails:\n- ' + '\n- '.join(result['errors'])))
