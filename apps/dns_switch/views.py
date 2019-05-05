from collections import defaultdict
import logging
import json

from django.shortcuts import render
from django.http import JsonResponse
from django.views import View
from django.contrib.auth.mixins import LoginRequiredMixin
from rest_framework import viewsets, filters
from rest_framework.pagination import PageNumberPagination
from django_filters.rest_framework import DjangoFilterBackend

from . import models, serializers
from .utils import update_aliyun_sub_domain_records
from .utils import update_dnspod_sub_domain_records
from opstools.dnssdk.alidns import set_domain_record_status
from opstools.dnssdk.dnspod import RecordStatus
from gpublish.tools import allow_user_list
# Create your views here.

logger = logging.getLogger('dns_switch')

class CustomPagination(PageNumberPagination):
    """
    定制化分页
    """
    page_size = 5
    page_size_query_param = 'page_size'
    page_query_param = 'page'
    max_page_size = 100


class HomeView(LoginRequiredMixin, View):
    def get(self, request):
        return render(request, 'dns_switch/home.html', locals())


class AliYunView(LoginRequiredMixin, View):
    def get(self, request):
        if request.user.username not in allow_user_list:
            return render(request, "gpublish/403.html", {"username": request.user.username})

        domains_list = []
        aliyun_domains = models.DomainInfo.objects.values_list('domain').filter(platform=1)
        for item in aliyun_domains:
            domains_list.append(item[0])
        return render(request, 'dns_switch/aliyun.html', locals())

    def post(self, request):
        post_data = json.loads(request.body.decode())
        # 写日志
        logger.info('request：%s params: %s' % (request.path, post_data))

        idc_record_id = []  # 记录该机房所有的record_id
        line_record_id = [] # 记录该线路所有的record_id
        domain = post_data.get('domain')
        if not domain:
            return JsonResponse({
                'rc': 1,
                'result': '请求错误！缺少域名参数'
            })

        idc = post_data.get('idc')
        idc_state_raw = post_data.get('idc_state')
        set_idc_results = {'status': 0, 'msg': ''}
        if idc:
            if idc_state_raw:
                idc_state = 'enable'
            else:
                idc_state = 'disable'

            # 获取该域名指定机房的record_id
            idc_data = models.RecordInfo.objects.filter(domain_data__domain=domain).filter(ip_data__idc__name=idc)
            for item in idc_data:
                idc_record_id.append(item.record_id)
            # 将该域名指定机房设置成idc_stat
            set_idc_results['idc'] = idc
            for record_id in idc_record_id:
                result = set_domain_record_status(record_id, idc_state)
                # 写日志
                logger.info(result)
                if result['Status'].lower() != idc_state:
                    set_idc_results['status'] += 1
            if set_idc_results['status'] == 0:
                set_idc_results['msg'] = "[%s]解析记录设置成[%s]成功" % (idc, idc_state.capitalize())
            else:
                set_idc_results['msg'] = "[%s]解析记录设置[%s]失败" % (idc, idc_state.capitalize())

        line = post_data.get('line')
        line_state_raw = post_data.get('line_state')
        set_line_results = {'status': 0, 'msg': ''}
        if line:
            if line_state_raw:
                line_state = 'enable'
            else:
                line_state = 'disable'

            # 获取该域名指定线路的record_id
            line_choices_reverse = dict((v, k) for k, v in models.IPInfo.line_choices)
            line_data = models.RecordInfo.objects.filter(domain_data__domain=domain).filter(ip_data__line=line_choices_reverse[line])
            for item in line_data:
                line_record_id.append(item.record_id)
            # 将该域名指定线路设置成line_state
            set_line_results['line'] = line
            for record_id in line_record_id:
                result = set_domain_record_status(record_id, line_state)
                # 写日志
                logger.info(result)
                if result['Status'].lower() != line_state:
                    set_line_results['status'] += 1
            if set_line_results['status'] == 0:
                set_line_results['msg'] = "[%s]解析记录设置成[%s]成功" % (line, line_state.capitalize())
            else:
                set_line_results['msg'] = "[%s]解析记录设置[%s]失败" % (line, line_state.capitalize())

        status_choices_reverse = dict((v, k) for k, v in models.SwitchLog.status_choices)
        if set_idc_results.get('idc'):
            # 操作记录到数据库
            try:
                record = "%s | %s | %s" % (domain, ",".join(idc_record_id), idc)
                switch_log = models.SwitchLog(
                    record=record,
                    user=request.user.username,
                    status=status_choices_reverse[idc_state]
                )
                switch_log.save()
            except Exception as e:
                logger.error("数据库写入错误：%s" % e)
            return JsonResponse({
                'rc': 0,
                'result': set_idc_results
            })
        elif set_line_results.get('line'):
            # 操作记录到数据库
            try:
                record = "%s | %s | %s" % (domain, ",".join(line_record_id), line)
                switch_log = models.SwitchLog(
                    record=record,
                    user=request.user.username,
                    status=status_choices_reverse[line_state]
                )
                switch_log.save()
            except Exception as e:
                logger.error("数据库写入错误：%s" % e)
            return JsonResponse({
                'rc': 0,
                'result': set_line_results
            })
        else:
            return JsonResponse({
                'rc': 1,
                'result': '请求参数错误！'
            })


class DNSPodView(LoginRequiredMixin, View):
    def get(self, request):
        if request.user.username not in allow_user_list:
            return render(request, "gpublish/403.html", {"username": request.user.username})

        domains_list = []
        dnspod_domains = models.DomainInfo.objects.values_list('domain').filter(platform=0)
        for item in dnspod_domains:
            domains_list.append(item[0])
        return render(request, 'dns_switch/dnspod.html', locals())

    def post(self, request):
        dnspod_domain = 'ztinfoga.com'
        post_data = json.loads(request.body.decode())
        # 写日志
        logger.info('request：%s params: %s' % (request.path, post_data))

        idc_record_id = []  # 记录该机房所有的record_id
        line_record_id = [] # 记录该线路所有的record_id
        domain = post_data.get('domain')
        if not domain:
            return JsonResponse({
                'rc': 1,
                'result': '请求错误！缺少域名参数'
            })

        idc = post_data.get('idc')
        idc_state_raw = post_data.get('idc_state')
        set_idc_results = {'status': 0, 'msg': ''}
        if idc:
            if idc_state_raw:
                idc_state = 'enable'
            else:
                idc_state = 'disable'

            # 获取该域名指定机房的record_id
            idc_data = models.RecordInfo.objects.filter(domain_data__domain=domain).filter(ip_data__idc__name=idc)
            for item in idc_data:
                idc_record_id.append(item.record_id)
            # 将该域名指定机房设置成idc_stat
            set_idc_results['idc'] = idc
            for record_id in idc_record_id:
                rs = RecordStatus(domain=dnspod_domain, record_id=record_id, status=idc_state)
                result = rs()
                # 写日志
                logger.info(result['status'])
                if 'successful' not in result['status']['message']:
                    set_idc_results['status'] += 1
            if set_idc_results['status'] == 0:
                set_idc_results['msg'] = "[%s]解析记录设置成[%s]成功" % (idc, idc_state.capitalize())
            else:
                set_idc_results['msg'] = "[%s]解析记录设置[%s]失败" % (idc, idc_state.capitalize())

        line = post_data.get('line')
        line_state_raw = post_data.get('line_state')
        set_line_results = {'status': 0, 'msg': ''}
        if line:
            if line_state_raw:
                line_state = 'enable'
            else:
                line_state = 'disable'

            # 获取该域名指定线路的record_id
            line_choices_reverse = dict((v, k) for k, v in models.IPInfo.line_choices)
            line_data = models.RecordInfo.objects.filter(domain_data__domain=domain).filter(ip_data__line=line_choices_reverse[line])
            for item in line_data:
                line_record_id.append(item.record_id)
            # 将该域名指定线路设置成line_state
            set_line_results['line'] = line
            for record_id in line_record_id:
                rs = RecordStatus(domain=dnspod_domain, record_id=record_id, status=line_state)
                result = rs()
                # 写日志
                logger.info(result['status'])
                if 'successful' not in result['status']['message']:
                    set_line_results['status'] += 1
            if set_line_results['status'] == 0:
                set_line_results['msg'] = "[%s]解析记录设置成[%s]成功" % (line, line_state.capitalize())
            else:
                set_line_results['msg'] = "[%s]解析记录设置[%s]失败" % (line, line_state.capitalize())

        status_choices_reverse = dict((v, k) for k, v in models.SwitchLog.status_choices)
        if set_idc_results.get('idc'):
            # 操作记录到数据库
            try:
                record = "%s | %s | %s" % (domain, ",".join(idc_record_id), idc)
                switch_log = models.SwitchLog(
                    record=record,
                    user=request.user.username,
                    status=status_choices_reverse[idc_state]
                )
                switch_log.save()
            except Exception as e:
                logger.error("数据库写入错误：%s" % e)
            return JsonResponse({
                'rc': 0,
                'result': set_idc_results
            })
        elif set_line_results.get('line'):
            # 操作记录到数据库
            try:
                record = "%s | %s | %s" % (domain, ",".join(line_record_id), line)
                switch_log = models.SwitchLog(
                    record=record,
                    user=request.user.username,
                    status=status_choices_reverse[line_state]
                )
                switch_log.save()
            except Exception as e:
                logger.error("数据库写入错误：%s" % e)
            return JsonResponse({
                'rc': 0,
                'result': set_line_results
            })
        else:
            return JsonResponse({
                'rc': 1,
                'result': '请求参数错误！'
            })


class RetrieveRecordInfoView(LoginRequiredMixin, View):
    """
    获取AliYun/DNSPod指定域名{机房：解析状态，线路：解析状态}
    """

    def get(self, request, platform):
        return_dict = dict()
        idc_states_raw = defaultdict(list)
        line_states_raw = defaultdict(list)
        idc_states = dict()
        line_states = dict()
        domain = request.GET.get('domain')
        if domain and domain.strip():
            if platform.lower() == "aliyun":
                # 从阿里云更新该域名的所有A记录
                sub_domain = domain.split(".mobileztgame.com")[0]
                update_aliyun_sub_domain_records(domain, sub_domain)
            elif platform.lower() == "dnspod":
                # 从万网更新该域名的所有A记录
                sub_domain = domain.split(".ztinfoga.com")[0]
                update_dnspod_sub_domain_records(domain, sub_domain)
            else:
                return JsonResponse({'rc': 1, 'msg': '请求参数错误(platform=aliyun||platform=dnspod)'})

            # 处理数据
            domain_query_all = models.RecordInfo.objects.filter(domain_data__domain=domain)
            for item in domain_query_all:
                idc_states_raw[item.ip_data.idc.name].append(item.get_record_status_display())
                line_states_raw[item.ip_data.get_line_display()].append(item.get_record_status_display())
        # 任何一个机房(任何一条线路)只要有enable状态，则该机房(该线路)显示enable
        # 任何一个机房(任何一条线路)都为disable状态，则该机房(该线路)显示disable
        for key, value in idc_states_raw.items():
            if 'enable' in value:
                idc_states[key] = 'enable'
            else:
                idc_states[key] = 'disable'
        for key, value in line_states_raw.items():
            if 'enable' in value:
                line_states[key] = 'enable'
            else:
                line_states[key] = 'disable'
        return_dict.update(idc_states=idc_states, line_states=line_states)
        return JsonResponse(return_dict)


class RecordInfoViewset(LoginRequiredMixin, viewsets.ModelViewSet):
    queryset = models.RecordInfo.objects.all()
    serializer_class = serializers.RecordInfoSerializer
    pagination_class = CustomPagination
    filter_backends = (DjangoFilterBackend, filters.SearchFilter, filters.OrderingFilter)
    # ordering_fields = ('ip_data', 'sub_domain', 'domain', 'domain_data', 'record_id', 'record_status', 'platform')
    search_fields = (
        'ip_data__ip', 'ip_data__idc__name', 'ip_data__line', 'sub_domain', 'domain',
        'domain_data__domain', 'domain_data__description', 'record_id', 'record_status',
        'platform')
    ordering_fields = '__all__'
    ordering = ('sub_domain', )


class DomainInfoViewset(LoginRequiredMixin, viewsets.ModelViewSet):
    queryset = models.DomainInfo.objects.all()
    serializer_class = serializers.DomainInfoSerializer


class SwitchLogViewset(LoginRequiredMixin, viewsets.ModelViewSet):
    queryset = models.SwitchLog.objects.all()
    serializer_class = serializers.SwitchLogSerializer
