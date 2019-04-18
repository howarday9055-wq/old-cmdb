from collections import defaultdict

from django.shortcuts import render
from django.http import JsonResponse
from django.views import View
from django.contrib.auth.mixins import LoginRequiredMixin
from rest_framework import viewsets, filters
from rest_framework.pagination import PageNumberPagination
from django_filters.rest_framework import DjangoFilterBackend

from . import models, serializers
from opstools.dnssdk.alidns import describe_sub_domain_records
# Create your views here.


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
        domains_list = []
        platform_domains = models.RecordInfo.objects.values_list('domain_data').filter(platform=1).distinct()
        for item in platform_domains:
            res = models.DomainInfo.objects.get(id=item[0])
            domains_list.append(res)
        # # 从request获取域名，显示该域名切换的信息
        # domain = request.GET.get('domain')
        # if domain and domain.strip():
        #     idc_list = []
        #     line_list = []
        #     domain_data = models.RecordInfo.objects.filter(domain_data__domain=domain)
        #     for item in domain_data:
        #         idc_list.append(item.ip_data.idc.name)
        #         line_list.append(item.ip_data.line)
        #     idc_set = set(idc_list)
        #     line_set = set(line_list)
        return render(request, 'dns_switch/aliyun.html', locals())


class DNSPodView(LoginRequiredMixin, View):
    def get(self, request):
        return render(request, 'dns_switch/dnspod.html', locals())


class RetrieveRecordInfoView(LoginRequiredMixin, View):
    """
    获取指定域名{机房：解析状态，线路：解析状态}
    """
    def get(self, request):
        return_dict = dict()
        idc_states_raw = defaultdict(list)
        line_states_raw = defaultdict(list)
        idc_states = dict()
        line_states = dict()
        domain = request.GET.get('domain')
        if domain and domain.strip():
            # 从万网更新该域名的所有A记录
            sub_domain = models.RecordInfo.objects.filter(domain_data__domain=domain)[0].sub_domain
            models.RecordInfo.objects.filter(sub_domain=sub_domain).delete()
            res = describe_sub_domain_records(sub_domain)
            for item in res['DomainRecords']['Record']:
                if item['Status'] == 'enable'.upper():
                    record_status = 0
                else:
                    record_status = 1
                models.RecordInfo.objects.create(
                    ip_data=models.IPInfo.objects.get(ip=item['Value']),
                    sub_domain=item['RR'],
                    domain=item['DomainName'],
                    domain_data=models.DomainInfo.objects.get(domain=item['RR'] + "." + item['DomainName']),
                    record_id=item['RecordId'],
                    record_status=record_status,
                    platform=1
                )

            # 处理数据
            domain_query_all = models.RecordInfo.objects.filter(domain_data__domain=domain)
            for item in domain_query_all:
                idc_states_raw[item.ip_data.idc.name].append(item.get_record_status_display())
                line_states_raw[item.ip_data.get_line_display()].append(item.get_record_status_display())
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
