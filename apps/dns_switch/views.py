from django.shortcuts import render
from django.views import View
from django.contrib.auth.mixins import LoginRequiredMixin
from rest_framework import viewsets

from . import models, serializers
# Create your views here.

class HomeView(LoginRequiredMixin, View):
    def get(self, request):
        return render(request, 'dns_switch/home.html', locals())


class RecordInfoViewset(LoginRequiredMixin, viewsets.ModelViewSet):
    queryset = models.RecordInfo.objects.all()
    serializer_class = serializers.RecordInfoSerializer


class DomainInfoViewset(LoginRequiredMixin, viewsets.ModelViewSet):
    queryset = models.DomainInfo.objects.all()
    serializer_class = serializers.DomainInfoSerializer


class SwitchLogViewset(LoginRequiredMixin, viewsets.ModelViewSet):
    queryset = models.SwitchLog.objects.all()
    serializer_class = serializers.SwitchLogSerializer
