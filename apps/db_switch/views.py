from django.shortcuts import render
from django.http import JsonResponse
from django.forms.models import model_to_dict
from django.views import View

from rest_framework import viewsets

from . import models
from . import serializers
# Create your views here.


class HomeView(View):

    def get(self, request):
        query_all = models.SwitchDB.objects.all()
        return render(request, 'db_switch/home_test.html', locals())


class SwitchMasterSlaveView(View):

    pass


class DataListViewSet(viewsets.ModelViewSet):
    queryset = models.SwitchDB.objects.all()
    serializer_class = serializers.SwitchDBSerializer


class TestView(View):

    def get(self, request):
        # return JsonResponse({'message': 'hello wold'})
        return render(request, 'db_switch/test.html', locals())
