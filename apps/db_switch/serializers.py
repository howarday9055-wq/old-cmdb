from rest_framework import serializers

from .models import SwitchDB, Passport
from assets.models import IDC, Asset

class IDCSerializer(serializers.ModelSerializer):
    class Meta:
        model = IDC
        fields = '__all__'


class AssetSerializer(serializers.ModelSerializer):
    class Meta:
        model = Asset
        fields = ('private_ip1', 'hostname')


class SwitchDBSerializer(serializers.ModelSerializer):
    idc1 = IDCSerializer()
    idc2 = IDCSerializer()
    current_idc = IDCSerializer()
    business_hosts = AssetSerializer(many=True)

    class Meta:
        model = SwitchDB
        fields = '__all__'