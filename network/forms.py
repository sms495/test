from django import forms
from network.models import Product, Factory, Network, Entrepreneur


class ProductForm(forms.ModelForm):
    # Добавляем поля для продуктов и для выбора владельца
    owner_choice = forms.ChoiceField(
        label="Владелец (организация)",
        required=True,
        widget=forms.Select(attrs={'class': 'form-control'})
    )

    class Meta:
        model = Product
        fields = ['name', 'model']
        widgets = {
            'name': forms.TextInput(attrs={'class': 'form-control'}),
            'model': forms.TextInput(attrs={'class': 'form-control'}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        # Формируем список всех возможных организаций
        choices = []
        for f in Factory.objects.all():
            choices.append((f'factory_{f.id}', f'Завод: {f.name}'))
        for n in Network.objects.all():
            choices.append((f'network_{n.id}', f'Сеть: {n.name}'))
        for e in Entrepreneur.objects.all():
            choices.append((f'ent_{e.id}', f'ИП: {e.name}'))
        self.fields['owner_choice'].choices = choices
