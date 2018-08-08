from assets import models
from rest_framework import serializers
from django.contrib.auth.models import User


class AssetOriginSerializer(serializers.Serializer):
    asset_type_choice = (
        ("pm", "物理服务器"),
        ("vm", "虚拟服务器"),
    )

    asset_status_choice = (
        (0, "在线"),
        (1, "下线"),
        (2, "未知"),
        (3, "故障"),
        (4, "备用"),
    )

    asset_type = serializers.ChoiceField(choices=asset_type_choice, default="pm")
    hostname = serializers.CharField(max_length=64)
    sn = serializers.CharField(max_length=128)
    status = serializers.ChoiceField(choices=asset_status_choice, default=0)
    os_type = serializers.CharField(max_length=64)
    public_ip = serializers.IPAddressField(required=False, allow_blank=True, allow_null=True)
    private_ip1 = serializers.IPAddressField()
    private_ip2 = serializers.IPAddressField(required=False, allow_blank=True, allow_null=True)
    private_ip3 = serializers.IPAddressField(required=False, allow_blank=True, allow_null=True)
    cpu = serializers.IntegerField(required=False, allow_null=True)
    memory = serializers.IntegerField(required=False, allow_null=True)
    disk = serializers.IntegerField(required=False, allow_null=True)
    memo = serializers.CharField(required=False, allow_blank=True, allow_null=True)

    def create(self, validated_data):
        return models.Asset.objects.create(**validated_data)

    def update(self, instance, validated_data):
        instance.asset_type = validated_data.get("asset_type", instance.asset_type)
        instance.hostname = validated_data.get("hostname", instance.hostname)
        instance.sn = validated_data.get("sn", instance.sn)
        instance.status = validated_data.get("status", instance.status)
        instance.os_type = validated_data.get("os_type", instance.status)
        instance.public_ip = validated_data.get("public_ip", instance.public_ip)
        instance.private_ip1 = validated_data.get("privated_ip1", instance.private_ip1)
        instance.private_ip2 = validated_data.get("privated_ip2", instance.private_ip2)
        instance.private_ip3 = validated_data.get("privated_ip3", instance.private_ip3)
        instance.cpu = validated_data.get("cpu", instance.cpu)
        instance.memory = validated_data.get("memory", instance.memory)
        instance.disk = validated_data.get("disk", instance.disk)
        instance.memo = validated_data.get("memo", instance.memo)
        instance.save()
        return instance


class AssetSerializer(serializers.ModelSerializer):
    owner = serializers.ReadOnlyField(source="owner.username")

    class Meta:
        model = models.Asset
        fields = (
            "id",
            "asset_type",
            "hostname",
            "sn",
            "status",
            "os_type",
            "public_ip",
            "private_ip1",
            "private_ip2",
            "private_ip3",
            "cpu",
            "memory",
            "disk",
            "owner"
        )
    """
    asset_type = ChoiceField(choices=(('pm', '物理服务器'), ('vm', '虚拟服务器')), label='资产类型', required=False)
    hostname = CharField(label='主机名', max_length=64, validators=[<UniqueValidator(queryset=Asset.objects.all())>])
    sn = CharField(label='资产序列号', max_length=128, validators=[<UniqueValidator(queryset=Asset.objects.all())>])
    status = ChoiceField(choices=((0, '在线'), (1, '下线'), (2, '未知'), (3, '故障'), (4, '备用')), label='设备状态', required=False, validators=[<django.core.validators.MinValueValidator object>, <django.core.validators.MaxValueValidator object>])
    os_type = CharField(label='操作系统', max_length=64)
    public_ip = IPAddressField(allow_null=True, label='公网IP', required=False)
    private_ip1 = IPAddressField(label='内网IP', validators=[<UniqueValidator(queryset=Asset.objects.all())>])
    private_ip2 = IPAddressField(allow_null=True, label='内网IP_2', required=False)
    private_ip3 = IPAddressField(allow_null=True, label='内网IP_3', required=False)
    cpu = IntegerField(allow_null=True, label='CPU', max_value=2147483647, min_value=-2147483648, required=False)
    memory = IntegerField(allow_null=True, label='内存', max_value=2147483647, min_value=-2147483648, required=False)
    disk = IntegerField(allow_null=True, label='硬盘', max_value=2147483647, min_value=-2147483648, required=False)
    """


class UserSerializer(serializers.ModelSerializer):
    assets = serializers.PrimaryKeyRelatedField(many=True, queryset=models.Asset.objects.all())

    class Meta:
        model = User
        fields = ("id", "username", "email", "assets")
