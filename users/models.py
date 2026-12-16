from io import BytesIO
from urllib.parse import urlparse
from uuid import uuid4

from django.contrib.auth.models import AbstractUser, BaseUserManager
from django.core.exceptions import ValidationError
from django.core.files.base import ContentFile
from django.db import models
from django.db.models.functions import Lower
from PIL import Image, ImageDraw, ImageFont


def check_github(url):
    if urlparse(url).hostname not in ("github.com", "www.github.com"):
        raise ValidationError("Укажите ссылку на GitHub.")


def make_avatar(name):
    image = Image.new("RGB", (128, 128), "#304db2")
    draw = ImageDraw.Draw(image)
    try:
        font = ImageFont.truetype("DejaVuSans.ttf", 72)
    except OSError:
        font = ImageFont.load_default(size=72)
    draw.text((64, 64), name[0].upper(), fill="white", font=font, anchor="mm")
    data = BytesIO()
    image.save(data, format="PNG")
    return ContentFile(data.getvalue(), name=f"{uuid4().hex}.png")


class UserManager(BaseUserManager):
    def create_user(self, email, password=None, **fields):
        user = self.model(email=email, **fields)
        user.set_password(password)
        user.save()
        return user

    def create_superuser(self, email, password=None, **fields):
        fields["is_staff"] = True
        fields["is_superuser"] = True
        return self.create_user(email, password, **fields)


class User(AbstractUser):
    username = None
    first_name = None
    last_name = None
    email = models.EmailField("Электронная почта", unique=True)
    name = models.CharField("Имя", max_length=124)
    surname = models.CharField("Фамилия", max_length=124)
    avatar = models.ImageField("Аватар", upload_to="avatars/", blank=True)
    about = models.TextField("О себе", max_length=256, blank=True)
    phone = models.CharField("Телефон", max_length=12, blank=True, null=True, unique=True)
    github_url = models.URLField("GitHub", blank=True, validators=[check_github])
    favorites = models.ManyToManyField("projects.Project", related_name="interested_users", blank=True)

    objects = UserManager()
    USERNAME_FIELD = "email"
    REQUIRED_FIELDS = ["name", "surname"]

    class Meta:
        constraints = [models.UniqueConstraint(Lower("email"), name="unique_email_lower")]
        verbose_name = "игрок"
        verbose_name_plural = "игроки"

    def save(self, *args, **kwargs):
        self.email = self.email.strip().lower()
        if not self.avatar:
            self.avatar = make_avatar(self.name)
        super().save(*args, **kwargs)

    def get_full_name(self):
        return f"{self.name} {self.surname}"

    def get_short_name(self):
        return self.name

    def __str__(self):
        return self.get_full_name()
