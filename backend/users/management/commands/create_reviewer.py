import os

from django.contrib.auth import get_user_model
from django.core.management.base import BaseCommand


class Command(BaseCommand):
    """Создаёт или обновляет учётную запись ревьюера."""

    help = 'Создаёт или обновляет суперпользователя для ревьюера.'

    def handle(self, *args, **options):
        user_model = get_user_model()
        username = os.getenv('REVIEW_USERNAME', 'review')
        email = os.getenv('REVIEW_EMAIL', 'review@admin.ru')
        password = os.getenv('REVIEW_PASSWORD', 'review1admin')

        user, created = user_model.objects.get_or_create(
            username=username,
            defaults={
                'email': email,
                'first_name': 'Review',
                'last_name': 'Admin',
            },
        )
        user.email = email
        user.is_staff = True
        user.is_superuser = True
        user.set_password(password)
        user.save()

        action = 'создан' if created else 'обновлён'
        self.stdout.write(
            self.style.SUCCESS(
                f'Ревьюер {username} ({email}) {action}.'
            )
        )
