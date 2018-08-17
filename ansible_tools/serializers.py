from ansible_tools import models
from rest_framework import serializers
from django.contrib.auth.models import User


class ProjectsNameSerializer(serializers.HyperlinkedModelSerializer):
    owner = serializers.ReadOnlyField(source="owner.email")

    class Meta:
        model = models.ProjectsName
        fields = ('id', 'name', 'repository_type', 'if_update', 'notes', 'owner')