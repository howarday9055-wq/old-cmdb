import subprocess
import os, json
import logging

from django.shortcuts import render
from django.http import JsonResponse
from django.views import View
from django.contrib.auth.mixins import LoginRequiredMixin

from rest_framework import viewsets, filters
from django_filters.rest_framework import DjangoFilterBackend

from .serializers import BusinessInfoSerializer
from .models import BusinessInfo, OperationLog
from dns_switch.views import CustomPagination
from assets.models import IDC
from gpublish.tools import allow_user_list
# Create your views here.
logger = logging.getLogger('dns_switch')


class BusinessInfoViewset(LoginRequiredMixin, viewsets.ModelViewSet):
    queryset = BusinessInfo.objects.all()
    serializer_class = BusinessInfoSerializer
    pagination_class = CustomPagination
    filter_backends = (DjangoFilterBackend, filters.SearchFilter, filters.OrderingFilter)
    search_fields = ('business', 'description', 'current_idc__name')
    ordering_fields = '__all__'
    ordering = ('business',)


class MSHomeView(LoginRequiredMixin, View):
    def get(self, request):
        if request.user.username not in allow_user_list:
            return render(request, "gpublish/403.html", {"username": request.user.username})

        query_all = BusinessInfo.objects.all()
        return render(request, 'db_switch/ms_home.html', locals())


class MalHomeView(LoginRequiredMixin, View):
    def get(self, request):
        if request.user.username not in allow_user_list:
            return render(request, "gpublish/403.html", {"username": request.user.username})

        query_all = BusinessInfo.objects.all()
        return render(request, 'db_switch/mal_home.html', locals())


class SwitchMasterSlaveView(LoginRequiredMixin, View):
    """
    主从复制切换
    """
    def get(self, request):
        if request.user.username not in allow_user_list:
            return render(request, "gpublish/403.html", {"username": request.user.username})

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
        # 记日志
        logger.info('#################################### 主从复制切换 ####################################')
        logger.info("获取数据：%s" % json.dumps(request.GET))

        if script_type == "python3":
            script_type = "/usr/local/python3.6.4/bin/python3"
        try:
            script_path = os.path.join(script_dir, script_name)
            cmd = "%s %s %s" % (script_type, script_path, idc_mapping[switch_to_idc])
            # 记日志
            logger.info("执行脚本：%s" % cmd)

            res = subprocess.Popen(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE, shell=True)
            stdoutdata, stderrdata = res.communicate()
            if res.wait() == 0:
                rc = 0
                msg = stdoutdata.decode()
                # 切换成功更新当前主库机房
                BusinessInfo.objects.filter(business=business).update(current_idc=IDC.objects.get(name=switch_to_idc))
            else:
                rc = 1
                if stdoutdata.decode():
                    msg = stdoutdata.decode() + stderrdata.decode()
                else:
                    msg = stderrdata.decode()
            # 记日志
            logger.info("脚本输出信息：\n%s" % msg)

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


class SwitchTroubleRoomView(LoginRequiredMixin, View):
    """
    主库机房故障，停止主从复制，提升从库为主库
    """
    def get(self, request):
        if request.user.username not in allow_user_list:
            return render(request, "gpublish/403.html", {"username": request.user.username})

        idc_mapping = {
            '嘉定机房': 'JD',
            '杨浦机房': 'YP',
            '国安机房': 'NH',
            '真如机房': 'ZR',
            '松江机房': 'SJ',
            '北京机房': 'BJ'
        }
        business = request.GET.get('business')
        switch_mal = request.GET.get('idc')
        bi = BusinessInfo.objects.get(business=business)
        mal_script_name = bi.mal_script_name
        mal_script_type = bi.mal_script_type
        mal_script_dir = bi.mal_script_dir
        all_idc = [item[0] for item in bi.all_idc.values_list('name')]
        switch_to_idc = list(set(all_idc).difference(set([switch_mal])))[0]
        # 记日志
        logger.info("################################### 主库机房故障切换 ###################################")
        logger.info("获取数据：%s" % json.dumps(request.GET))

        if mal_script_type == "python3":
            mal_script_type = "/usr/local/python3.6.4/bin/python3"
        try:
            mal_script_path = os.path.join(mal_script_dir, mal_script_name)
            cmd = "%s %s %s" % (mal_script_type, mal_script_path, idc_mapping[switch_to_idc])
            # 记日志
            logger.info("执行脚本：%s" % cmd)

            res = subprocess.Popen(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE, shell=True)
            stdoutdata, stderrdata = res.communicate()
            if res.wait() == 0:
                rc = 0
                msg = stdoutdata.decode()
                # 切换成功更新当前主库机房
                BusinessInfo.objects.filter(business=business).update(current_idc=IDC.objects.get(name=switch_to_idc))
            else:
                rc = 1
                if stdoutdata.decode():
                    msg = stdoutdata.decode() + stderrdata.decode()
                else:
                    msg = stderrdata.decode()
            # 记日志
            logger.info("脚本输出信息：\n%s" % msg)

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


class UpdateMasterIDCView(LoginRequiredMixin, View):
    def get(self, request):
        if request.user.username not in allow_user_list:
            return render(request, "gpublish/403.html", {"username": request.user.username})

        return render(request, 'db_switch/update_info.html', locals())


    def post(self, request):
        post_data = json.loads(request.body.decode())
        business = post_data.get('business')
        value = post_data.get('value').strip()
        name = post_data.get('name')
        business_ins = BusinessInfo.objects.get(business=business)
        all_idc = [item[0] for item in business_ins.all_idc.values_list('name')]
        if value not in all_idc:
            return JsonResponse({
                'rc': 1,
                'msg': '机房名称不合规则，请修改成[%s]其中的一个' % ','.join(all_idc)
            })
        # 更新数据库
        try:
            BusinessInfo.objects.filter(business=business).update(
                current_idc=IDC.objects.get(name=value)
            )
            rc = 0
            msg = "业务：%s，当前机房成功修改成：%s" % (business, value)
        except Exception as e:
            rc = 2
            msg = str(e)
        return JsonResponse({
            'rc': rc,
            'msg': msg
        })


class GetFormatDataView(LoginRequiredMixin, View):
    """
    业务主库机房更新数据API
    """
    def get(self, request):
        result = dict(data=[])
        try:
            res = BusinessInfo.objects.all()
            serializer = BusinessInfoSerializer(res, many=True)
            for item in serializer.data:
                result['data'].append({
                    'business': item['business'],
                    'current_idc': item['current_idc']['name'],
                    'desc': item['description'],
                    'ms_script': item['script_name'],
                    'mal_script': item['mal_script_name']
                })
            result['code'] = 0
            result['count'] = len(result['data'])
        except Exception as e:
            result['code'] = 1
            result['data'].append(str(e))
            result['count'] = 1
        return JsonResponse(result)