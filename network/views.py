from decimal import Decimal

from django.contrib.contenttypes.models import ContentType
from django.urls import reverse_lazy
from django.views.generic import ListView, CreateView
from rest_framework.viewsets import ModelViewSet
from django.db import transaction
from django.shortcuts import render, get_object_or_404, redirect

from network.forms import ProductForm
from network.models import Product, Network, Entrepreneur, Factory
from network.serializers import NetworkSerializer, EntrepreneurSerializer, FactorySerializer


class NetworkViewSet(ModelViewSet):
    queryset = Network.objects.all()
    serializer_class = NetworkSerializer


class EntrepreneurViewSet(ModelViewSet):
    queryset = Entrepreneur.objects.all()
    serializer_class = EntrepreneurSerializer


class FactoryViewSet(ModelViewSet):
    queryset = Factory.objects.all()
    serializer_class = FactorySerializer


class NetworkList(ListView):
    """Представление для отображения списка продуктов и их поставщиков"""
    model = Product
    template_name = 'network/table.html'
    context_object_name = 'products'

    def get_queryset(self):
        # Оптимизируем запросы для связей ManyToMany
        return Product.objects.prefetch_related('network_set', 'entrepreneur_set', 'factory_set').all()


class ProductCreateView(CreateView):
    """Класс для создания продуктов на форме add_product.html"""
    model = Product
    form_class = ProductForm
    template_name = 'network/add_product.html'
    success_url = reverse_lazy('network:base')

    def form_valid(self, form):
        with transaction.atomic():
            # 1. Сохраняем сам продукт
            self.object = form.save()

            # 2. Получаем выбранного владельца из заполнительной логики формы
            owner_data = form.cleaned_data['owner_choice']
            type_org, org_id = owner_data.split('_')

            # 3. Привязываем продукт к организации
            if type_org == 'factory':
                org = Factory.objects.get(id=org_id)
            elif type_org == 'network':
                org = Network.objects.get(id=org_id)
            else:
                org = Entrepreneur.objects.get(id=org_id)

            org.products.add(self.object)

        return super().form_valid(form)


def Supplier_list(request):
    # Получаем город для фильтрации
    city_filter = request.GET.get('city')

    factories = Factory.objects.all()
    networks = Network.objects.all()
    entrepreneurs = Entrepreneur.objects.all()

    if city_filter:
        factories = factories.filter(city__icontains=city_filter)
        networks = networks.filter(city__icontains=city_filter)
        entrepreneurs = entrepreneurs.filter(city__icontains=city_filter)

    context = {
        'factories': factories,
        'networks': networks,
        'entrepreneurs': entrepreneurs,
        'current_city': city_filter or ''
    }

    return render(request, 'network/suppliers.html', context)


def Purchase_view(request):
    """Отображение формы покупки с фильтрацией покупателей"""
    selection = request.GET.get('selection')
    if not selection:
        return redirect('network:base')

    try:
        parts = selection.split('_')
        product = get_object_or_404(Product, id=parts[1])
        supplier_type = parts[2]
        supplier_id = int(parts[3])

        if supplier_type == 'fact':
            supplier = get_object_or_404(Factory, id=supplier_id)
        elif supplier_type == 'net':
            supplier = get_object_or_404(Network, id=supplier_id)
        else:
            supplier = get_object_or_404(Entrepreneur, id=supplier_id)

        # Логика исключения: не берем модель Factory
        # Исключаем самого себя, если он Сеть или ИП
        buyers_networks = Network.objects.all()
        buyers_ents = Entrepreneur.objects.all()

        if supplier_type == 'net':
            buyers_networks = buyers_networks.exclude(id=supplier_id)
        elif supplier_type == 'ent':
            buyers_ents = buyers_ents.exclude(id=supplier_id)

        context = {
            'product': product,
            'supplier': supplier,
            'supplier_type': supplier_type,
            'buyers_networks': buyers_networks,
            'buyers_ents': buyers_ents,
        }
        return render(request, 'network/purchase.html', context)
    except (IndexError, ValueError):
        return redirect('network:base')


def Create_order_view(request):
    """Обработка создания заказа: запись долга и привязка поставщика"""
    if request.method == 'POST':
        product_id = request.POST.get('product_id')
        supplier_type_code = request.POST.get('supplier_type')
        supplier_id = request.POST.get('supplier_id')
        buyer_choice = request.POST.get('buyer_choice')
        debt_amount_raw = request.POST.get('debt_amount', '0')

        # Очистка и конвертация суммы долга
        try:
            debt_val = Decimal(debt_amount_raw.replace(',', '.'))
        except:
            debt_val = Decimal('0.00')

        # Определяем объект покупателя
        b_type, b_id = buyer_choice.split('_')

        with transaction.atomic():
            if b_type == 'net':
                buyer = Network.objects.select_for_update().get(id=b_id)
            else:
                buyer = Entrepreneur.objects.select_for_update().get(id=b_id)

            # Определяем модель поставщика для GenericForeignKey
            if supplier_type_code == 'fact':
                supp_model = Factory
            elif supplier_type_code == 'net':
                supp_model = Network
            else:
                supp_model = Entrepreneur

            buyer.content_type = ContentType.objects.get_for_model(supp_model)
            buyer.object_id = supplier_id
            buyer.debt += debt_val
            buyer.products.add(product_id)
            buyer.save()

        return redirect('network:base')

    return redirect('network:base')


def Debt_report_view(request):
    # Получаем объекты, у которых есть поставщик
    networks = Network.objects.exclude(content_type__isnull=True)
    entrepreneurs = Entrepreneur.objects.exclude(content_type__isnull=True)
    elements = list(networks) + list(entrepreneurs)

    return render(request, 'network/debt_report.html', {'elements': elements})
