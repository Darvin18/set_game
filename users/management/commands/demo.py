from django.conf import settings
from django.core.management.base import BaseCommand, CommandError
from django.db import transaction

from projects.models import Project
from users.models import User


class Command(BaseCommand):
    help = "Создать демонстрационные встречи и трёх игроков для локальной проверки"

    @transaction.atomic
    def handle(self, *args, **options):
        if not settings.DEBUG:
            raise CommandError("Демонстрационные аккаунты доступны только при DEBUG=1.")
        if User.objects.filter(email__in=["anna@example.com", "boris@example.com", "vera@example.com"]).exists():
            raise CommandError("Демонстрационные адреса уже заняты. Данные сохранены без изменений.")

        anna = User.objects.create_user("anna@example.com", "Set-demo-2026", name="Анна", surname="Носова")
        boris = User.objects.create_user("boris@example.com", "Set-demo-2026", name="Борис", surname="Орлов")
        vera = User.objects.create_user("vera@example.com", "Set-demo-2026", name="Вера", surname="Петрова")

        evening = Project.objects.create(
            owner=anna, name="Вечер SET",
            description="Собираемся в пятницу к 19:00. Сначала разберём правила, потом сыграем по партии.",
        )
        practice = Project.objects.create(
            owner=anna, name="Тренировка для новичков",
            description="Учимся искать сеты по форме и цвету. Можно пользоваться подсказками.",
        )
        morning = Project.objects.create(
            owner=boris, name="Утренняя партия",
            description="В субботу в 10:00 играем за кофе. Приглашаю всех желающих.",
        )
        speed = Project.objects.create(
            owner=vera, name="Игра на скорость",
            description="Встречаемся после пар и сравниваем время прохождения полной колоды.",
        )
        evening.participants.add(anna, vera)
        practice.participants.add(anna, vera)
        morning.participants.add(boris)
        speed.participants.add(vera, anna)
        anna.favorites.add(morning)
        boris.favorites.add(evening, practice)
        self.stdout.write("Созданы три игрока и четыре встречи.")
