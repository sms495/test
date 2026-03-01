from network.models import Network, Entrepreneur, Factory
from rest_framework.serializers import ModelSerializer


class NetworkSerializer(ModelSerializer):
    class Meta:
        model = Network
        fields = '__all__'
        read_only_fields = ('debt', 'create_at')


class EntrepreneurSerializer(ModelSerializer):
    class Meta:
        model = Entrepreneur
        fields = '__all__'
        read_only_fields = ('debt', 'create_at')


class FactorySerializer(ModelSerializer):
    class Meta:
        model = Factory
        fields = '__all__'
        read_only_fields = ('create_at',)
