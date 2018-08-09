from assets import models
from rest_framework import serializers
from django.contrib.auth.models import User
from new_assets import views


class AssetSerializer(serializers.HyperlinkedModelSerializer):
    owner = serializers.ReadOnlyField(source="owner.username")
    url = serializers.HyperlinkedIdentityField(view_name="new_assets:asset-detail", lookup_field="private_ip1")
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
            "owner",
            "url"
        )


class UserSerializer(serializers.HyperlinkedModelSerializer):
    assets = serializers.HyperlinkedRelatedField(many=True, view_name="new_assets:asset-detail", read_only=True, lookup_field="private_ip1")
    url = serializers.HyperlinkedIdentityField(view_name="new_assets:user-detail")

    class Meta:
        model = User
        fields = ("id", "username", "email", "assets", "url")
