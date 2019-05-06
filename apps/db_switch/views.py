import subprocess
import os

from django.shortcuts import render
from django.http import JsonResponse
from django.views import View
from django.contrib.auth.mixins import LoginRequiredMixin

from rest_framework import viewsets, filters
from django_filters.rest_framework import DjangoFilterBackend

from .serializers import BusinessInfoSerializer
from .models import BusinessInfo, OperationLog
from dns_switch.views import CustomPagination
from giant_autoops.settings import BASE_SCRIPT_PATH
from assets.models import IDC
from gpublish.tools import allow_user_list
# Create your views here.


class BusinessInfoViewset(LoginRequiredMixin, viewsets.ModelViewSet):
    queryset = BusinessInfo.objects.all()
    serializer_class = BusinessInfoSerializer
    pagination_class = CustomPagination
    filter_backends = (DjangoFilterBackend, filters.SearchFilter, filters.OrderingFilter)
    search_fields = ('business', 'description', 'current_idc__name')
    ordering_fields = '__all__'
    ordering = ('business',)


class HomeView(LoginRequiredMixin, View):
    def get(self, request):
        if request.user.username not in allow_user_list:
            return render(request, "gpublish/403.html", {"username": request.user.username})

        query_all = BusinessInfo.objects.all()
        return render(request, 'db_switch/home.html', locals())


class SwitchMasterSlaveView(LoginRequiredMixin, View):
    def get(self, request):
        idc_mapping = {
            '嘉定机房': 'JD',
            '杨浦机房': 'YP',
            '国安机房': 'NH',
            '真如机房': 'ZR',
            '松江机房': 'SJ',
            '北京机房': 'BJ'
        }
        business = request.GET.get('business')
        switch_to_idc = request.GET.get('idc')
        checked = request.GET.get('checked')
        bi = BusinessInfo.objects.get(business=business)
        script_name = bi.script_name
        script_type = bi.script_type
        script_dir = bi.script_dir
        if script_type == "python3":
            script_type = "/usr/local/python3.6.4/bin/python3"
        try:
            script_path = os.path.join(script_dir, script_name)
            cmd = "%s %s %s" % (script_type, script_path, idc_mapping[switch_to_idc])
            res = subprocess.Popen(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE, shell=True)
            stdoutdata, stderrdata = res.communicate()
            if res.wait() == 0:
                rc = 0
                msg = stdoutdata.decode()
                # 切换成功更新当前主库机房
                BusinessInfo.objects.filter(business=business).update(current_idc=IDC.objects.get(name=switch_to_idc))
            else:
                rc = 1
                msg = stderrdata.decode()
        except Exception as e:
            rc = 1
            msg = e
        if rc == 0:
            OperationLog.objects.create(
                business=business,
                switch_to_idc=switch_to_idc,
                operator=request.user.username,
                status=True
            )
        else:
            OperationLog.objects.create(
                business=business,
                switch_to_idc=switch_to_idc,
                operator=request.user.username,
                status=False
            )
        return JsonResponse({
            'rc': rc,
            'msg': msg
        })
