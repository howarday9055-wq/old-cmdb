from rest_framework import serializers

from .models import BusinessInfo
from assets.models import IDC


class IDCSerializer(serializers.ModelSerializer):
    class Meta:
        model = IDC
        fields = ('name', )


class BusinessInfoSerializer(serializers.ModelSerializer):
    current_idc = IDCSerializer()
    all_idc = IDCSerializer(many=True)
    class Meta:
        model = BusinessInfo
        fields = '__all__'
