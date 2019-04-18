from rest_framework import serializers

from .models import IPInfo, DomainInfo, RecordInfo, SwitchLog
from db_switch.serializers import IDCSerializer

class IPInfoSerializer(serializers.ModelSerializer):
    idc = IDCSerializer()
    # line = serializers.ChoiceField(choices=IPInfo.line_choices)
    line = serializers.CharField(source='get_line_display')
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
    # record_status = serializers.ChoiceField(choices=RecordInfo.record_status_choice)
    # platform = serializers.ChoiceField(choices=RecordInfo.platform_choice)
    record_status = serializers.CharField(source='get_record_status_display')
    platform = serializers.CharField(source='get_platform_display')

    class Meta:
        model = RecordInfo
        fields = '__all__'

    def get_record_status(self, obj):
        return obj.get_record_status_display()


class SwitchLogSerializer(serializers.ModelSerializer):
    record = RecordInfoSerializer()
    class Meta:
        model = SwitchLog
        fields = '__all__'
