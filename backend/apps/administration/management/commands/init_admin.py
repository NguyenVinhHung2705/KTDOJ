from getpass import getpass
import sys

from django.contrib.auth.models import User
from django.contrib.auth.password_validation import validate_password
from django.core.management.base import BaseCommand, CommandError
from django.db import transaction
from apps.administration.models import Audit


class Command(BaseCommand):
    help = "Create the first local administrator"

    @transaction.atomic
    def handle(self, **kwargs):
        if User.objects.filter(is_superuser=True).exists():
            raise CommandError("Đã có quản trị viên.")
        password = getpass("Mật khẩu quản trị: ") if sys.stdin.isatty() else sys.stdin.readline().strip()
        validate_password(password)
        user = User.objects.create_superuser("ktadmin", "admin@ktdoj.local", password)
        Audit.objects.create(actor=user, action="Khởi tạo quản trị", target=user.username)
        self.stdout.write("ktadmin")
