from rest_framework import serializers

from .models import IPInfo, DomainInfo, RecordInfo, SwitchLog
from db_switch.serializers import IDCSerializer

class IPInfoSerializer(serializers.ModelSerializer):
    idc = IDCSerializer()
    class Meta:
        model = IPInfo
        fields = '__all__'


class DomainInfoSerializer(serializers.ModelSerializer):
    class Meta:
        model = DomainInfo
        fields = '__all__'


class RecordInfoSerializer(serializers.ModelSerializer):
    ip_data = IPInfoSerializer()
    domain_data = DomainInfoSerializer()
    class Meta:
        model = RecordInfo
        fields = '__all__'


class SwitchLogSerializer(serializers.ModelSerializer):
    record = RecordInfoSerializer()
    class Meta:
        model = SwitchLog
        fields = '__all__'
