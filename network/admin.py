from django.contrib import admin, messages
from django.contrib.contenttypes.models import ContentType

from network.models import Product, Entrepreneur, Factory, Network


@admin.register(Product)
class ProductAdmin(admin.ModelAdmin):
    list_display = ['name', 'model']
    readonly_fields = ('date_release',)


@admin.register(Factory)
class FactoryAdmin(admin.ModelAdmin):
    list_display = ['name', 'email', 'country', 'city', 'street', 'number_house']
    list_filter = ('city', )
    readonly_fields = ('create_at',)


@admin.action(description='Очистить задолженность перед поставщиком')
def clear_debt_action(modeladmin, request, queryset):
    """
    Обнуляет поле debt для выбранных объектов и выводит уведомление с именами.
    """
    buyer_names = ", ".join([str(obj) for obj in queryset])
    updated_count = queryset.update(debt=0.00)

    message = f"Задолженность успешно очищена для {updated_count} объектов: {buyer_names}."
    modeladmin.message_user(request, message, messages.SUCCESS)


@admin.register(Network)
class NetworkAdmin(admin.ModelAdmin):
    list_display = ['name', 'email', 'country', 'city', 'street', 'number_house', 'debt']
    list_filter = ('city', )
    readonly_fields = ('create_at',)
    actions = [clear_debt_action]

    def get_fields(self, request, obj=None):
        fields = super().get_fields(request, obj)
        if obj is None:
            exclude_fields = ['products', 'content_type', 'object_id', 'debt']
            return [f for f in fields if f not in exclude_fields]
        return fields

    def save_model(self, request, obj, form, change):
        if not change:
            factory = Factory.objects.first()
            if factory:
                obj.content_type = ContentType.objects.get_for_model(Factory)
                obj.object_id = factory.id
        super().save_model(request, obj, form, change)


@admin.register(Entrepreneur)
class EntrepreneurAdmin(admin.ModelAdmin):
    list_display = ['name', 'email', 'country', 'city', 'street', 'number_house', 'debt']
    list_filter = ('city', )
    readonly_fields = ('create_at',)
    actions = [clear_debt_action]

    def get_fields(self, request, obj=None):
        fields = super().get_fields(request, obj)
        if obj is None:
            exclude_fields = ['products', 'content_type', 'object_id', 'debt']
            return [f for f in fields if f not in exclude_fields]
        return fields

    def save_model(self, request, obj, form, change):
        if not change:
            entrepreneur = Entrepreneur.objects.first()
            if entrepreneur:
                obj.content_type = ContentType.objects.get_for_model(Entrepreneur)
                obj.object_id = entrepreneur.id
        super().save_model(request, obj, form, change)
