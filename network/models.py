from django.db import models
from django.utils import timezone
from django.contrib.contenttypes.fields import GenericForeignKey
from django.contrib.contenttypes.models import ContentType


class Product(models.Model):
    """Модель продуктов"""
    name = models.CharField(max_length=150, verbose_name="Наименование")
    model = models.CharField(max_length=150, verbose_name="Модель")
    date_release = models.DateTimeField(default=timezone.now, verbose_name="Дата выхода на рынок")

    def __str__(self):
        return f"{self.name} {self.model}"

    class Meta:
        verbose_name = "Продукт"
        verbose_name_plural = "Продукты"
        ordering = ["name", "model", "-date_release"]


class BaseNetwork(models.Model):
    """Абстрактная модель для всех звеньев сети"""
    name = models.CharField(max_length=100, verbose_name="Наименование")
    email = models.EmailField(verbose_name="Email")
    country = models.CharField(max_length=100, verbose_name="Страна")
    city = models.CharField(max_length=100, verbose_name="Город")
    street = models.CharField(max_length=100, verbose_name="Улица")
    number_house = models.CharField(max_length=10, verbose_name="Номер дома")
    products = models.ManyToManyField(Product, verbose_name="Продукты", blank=True)
    create_at = models.DateTimeField(verbose_name="Дата создания", auto_now_add=True)

    class Meta:
        abstract = True


class Factory(BaseNetwork):
    """Уровень 0. Поставщиков нет по условию иерархии"""
    def __str__(self):
        return f"Завод: {self.name}"

    class Meta:
        verbose_name = "Завод"
        verbose_name_plural = "Заводы"


class SupplierLinkMixin(models.Model):
    """Миксин для добавления связи с поставщиком и долга"""
    content_type = models.ForeignKey(ContentType, on_delete=models.CASCADE, verbose_name="Тип поставщика")
    object_id = models.PositiveIntegerField(verbose_name="ID поставщика")
    supplier = GenericForeignKey('content_type', 'object_id')

    debt = models.DecimalField(
        max_digits=20,
        decimal_places=2,
        default=0.00,
        verbose_name="Задолженность перед поставщиком"
    )

    class Meta:
        abstract = True


class Network(BaseNetwork, SupplierLinkMixin):
    """Модель Розничной сети. Уровень зависит от поставщика (1 или 2)"""
    def __str__(self):
        return f"Сеть: {self.name}"

    class Meta:
        verbose_name = "Розничная сеть"
        verbose_name_plural = "Розничные сети"


class Entrepreneur(BaseNetwork, SupplierLinkMixin):
    """Модель ИП. Уровень зависит от поставщика (1 или 2)"""
    def __str__(self):
        return f"ИП: {self.name}"

    class Meta:
        verbose_name = "Индивидуальный предприниматель"
        verbose_name_plural = "Индивидуальные предприниматели"
