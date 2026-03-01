from django.urls import path

from network.apps import NetworkConfig
from network.views import NetworkList, ProductCreateView, Supplier_list, Purchase_view, Create_order_view, \
    Debt_report_view

app_name = NetworkConfig.name


urlpatterns = [
    path('base/', NetworkList.as_view(), name='base'),
    path('product/add/', ProductCreateView.as_view(), name='add_product'),
    path('suppliers/', Supplier_list, name='supplier_list'),
    path('product/buy/', Purchase_view, name='purchase_view'),
    path('product/confirm/', Create_order_view, name='create_order'),
    path('debts/', Debt_report_view, name='debt_report'),
]
