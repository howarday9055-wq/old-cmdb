import time
from collections import defaultdict

from django.shortcuts import render
from django.http import JsonResponse
from django.views import View
from django.forms.models import model_to_dict
from django.contrib.auth.mixins import LoginRequiredMixin

from rest_framework import viewsets

from . import models
from . import serializers
from .tools import ExecMysql, verify_replica_done
# Create your views here.


class HomeView(LoginRequiredMixin, View):

    def get(self, request):
        query_all = models.SwitchDB.objects.all()
        return render(request, 'db_switch/home_test.html', locals())


class SwitchMasterSlaveView(LoginRequiredMixin, View):

    def str2list(self, strs, split=','):
        return strs.split(split)

    def post(self, request):
        # 获取要操作的对象
        business_name = request.POST.get('name')
        # 切换前主从IP对应关系
        master_slave_ip_mapping = {}
        # 切换前从主IP对应关系
        slave_master_ip_mapping = {}
        switch_data = models.SwitchDB.objects.get(name=business_name)
        current_idc = switch_data.current_idc.name
        idc1 = switch_data.idc1.name
        idc2 = switch_data.idc2.name
        # 获取主从库的机器列表
        if current_idc == idc1:
            master_mysql_hosts = self.str2list(switch_data.idc1_hosts)
            slave_mysql_hosts = self.str2list(switch_data.idc2_hosts)
        else:
            master_mysql_hosts = self.str2list(switch_data.idc2_hosts)
            slave_mysql_hosts = self.str2list(switch_data.idc1_hosts)

        admin_db_config = model_to_dict(models.Passport.objects.get(pid=100))
        # 记录主从IP对应关系
        for sip in slave_mysql_hosts:
            admin_db_config['host'] = sip
            slave_em = ExecMysql(**admin_db_config)
            slave_info = slave_em.show_slave_status()
            slave_em.close()
            master_slave_ip_mapping[slave_info['master_host']] = sip
            slave_master_ip_mapping[sip] = slave_info['master_host']

        # 返回数据
        return_data = {}
        # 主库设置只读，并检测主从同步是否完成
        return_data['msg'] = []
        for mip in master_mysql_hosts:
            admin_db_config['host'] = mip
            master_em = ExecMysql(**admin_db_config)
            master_em.set_read_only(read_only=1)
            master_em.close()
            sip = master_slave_ip_mapping[mip]
            # 循环检测3次
            for n in range(3):
                verify_res = verify_replica_done(mip, sip, **admin_db_config)
                if verify_res['return_code'] == 0:
                    return_data['msg'].append('%s=>%s同步完成' % (mip, sip))
                    break
                else:
                    time.sleep(0.5)
                    continue
        # 没有完全同步返回
        if len(return_data['msg']) != len(master_mysql_hosts):
            # 恢复可写
            for mip in master_mysql_hosts:
                admin_db_config['host'] = mip
                master_em = ExecMysql(**admin_db_config)
                master_em.set_read_only(read_only=0)
                master_em.close()
            return_data['rc'] = 1
            return_data['error'] = "没有完全同步"
            return_data['master_slave_ip_mapping'] = master_slave_ip_mapping
            return JsonResponse(return_data)

        # 从库停止slave
        slave_master_info = defaultdict(dict)
        for sip in slave_mysql_hosts:
            admin_db_config['host'] = sip
            slave_em = ExecMysql(**admin_db_config)
            slave_em.stop_slave(reset=True)
            res = slave_em.show_master_status()
            slave_master_info[sip].update({
                'master_log_file': res['master_log_file'],
                'master_log_pos': res['master_log_pos']
            })
            slave_em.close()

        # 执行主从切换
        return_data = {}
        return_data['msg'] = []
        replica_db_config = model_to_dict(models.Passport.objects.get(name=business_name))
        replica_data = {}
        flag = 0
        for mip in master_mysql_hosts:
            admin_db_config['host'] = mip
            master_em = ExecMysql(**admin_db_config)
            sip = master_slave_ip_mapping[mip]
            replica_data['master_host'] = sip
            replica_data['master_port'] = replica_db_config['port']
            replica_data['master_user'] = replica_db_config['user']
            replica_data['master_pass'] = replica_db_config['password']
            replica_data['master_log_file'] = slave_master_info[sip]['master_log_file']
            replica_data['master_log_pos'] = slave_master_info[sip]['master_log_pos']
            master_em.set_master_slave_replication(**replica_data)
            slave_info = master_em.show_slave_status()
            if slave_info['slave']:
                flag += 1
            else:
                return_data['msg'].append('%s=>%s主从切换失败' % (mip, sip))
        if flag < 4:
            return_data['rc'] = 2
            return_data['error'] = "主从切换部分失败"
            return_data['master_slave_ip_mapping'] = master_slave_ip_mapping
            return JsonResponse(return_data)

        ret_data = []
        for mip, sip in slave_master_ip_mapping:
            admin_db_config['host'] = mip
            master_em = ExecMysql(**admin_db_config)
            master_info = master_em.show_master_status()
            admin_db_config['host'] = sip
            slave_em = ExecMysql(**admin_db_config)
            slave_info = slave_em.show_slave_status()
            ret_data.append([master_info, slave_info])
        return JsonResponse(ret_data, safe=False)
        # 分发配置文件



class DataListViewSet(LoginRequiredMixin, viewsets.ModelViewSet):
    queryset = models.SwitchDB.objects.all()
    serializer_class = serializers.SwitchDBSerializer


class TestView(LoginRequiredMixin, View):

    def get(self, request):
        # return JsonResponse({'message': 'hello wold'})
        return render(request, 'db_switch/test.html', locals())
