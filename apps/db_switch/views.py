import time
import json
import logging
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

logger = logging.getLogger('common')


class HomeView(LoginRequiredMixin, View):

    def get(self, request):
        query_all = models.SwitchDB.objects.all()
        return render(request, 'db_switch/home_test.html', locals())


class SwitchMasterSlaveView(LoginRequiredMixin, View):

    def str2list(self, strs, split=','):
        return strs.split(split)

    def post(self, request):
        # 获取要操作的对象
        post_data = json.loads(request.body.decode())
        business_name = post_data.get('name')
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
            switch_idc = idc2
            master_mysql_hosts = self.str2list(switch_data.idc1_hosts)
            slave_mysql_hosts = self.str2list(switch_data.idc2_hosts)
        else:
            switch_idc = idc1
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

        # 日志
        logger.info('当前主库机房：%s\t切换到：%s' % (current_idc, switch_idc))
        logger.info('主从对应关系：\n%s' % json.dumps(master_slave_ip_mapping, indent=4))

        # 返回数据
        return_data_1 = dict(rc=1, success=[], error=[], mapping=master_slave_ip_mapping, tag="部分同步未完成")
        # 主库设置只读，并检测主从同步是否完成
        # 日志
        logger.info('设置只读，并检测主从同步是否完成')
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
                    return_data_1['success'].append(verify_res['msg'])
                    # 日志
                    logger.info(verify_res['msg'])
                    break
                else:
                    # 日志
                    logger.warning(verify_res['msg'])
                    if n == 2:
                        return_data_1['error'].append(verify_res['msg'])
                    time.sleep(0.5)
                    continue
        # 日志
        logger.info('检测完成')
        # 没有完全同步返回
        if len(return_data_1['success']) != len(master_mysql_hosts):
            # 恢复可写
            for mip in master_mysql_hosts:
                admin_db_config['host'] = mip
                master_em = ExecMysql(**admin_db_config)
                master_em.set_read_only(read_only=0)
                master_em.close()
            # 日志
            logger.error(return_data_1)
            return JsonResponse(return_data_1)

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
        # 日志
        logger.info("从库停止slave，从库的master_status：\n%s" % json.dumps(slave_master_info, indent=4))

        # 执行主从切换
        # 日志
        logger.info('执行主从切换')
        return_data_2 = dict(rc=2, success=[], error=[], mapping=master_slave_ip_mapping, tag="主从切换部分失败")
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
                return_data_2['success'].append('%s=>%s主从切换成功' % (mip, sip))
                # 日志
                logger.info("%s成为从库\n%s" %(mip, json.dumps(slave_info, indent=4)))
            else:
                return_data_2['error'].append('%s=>%s主从切换失败' % (mip, sip))
                # 日志
                logger.error('%s=>%s主从切换失败' % (mip, sip))
        if flag < len(master_mysql_hosts):
            # 日志
            logger.error(return_data_2)
            return JsonResponse(return_data_2)

        # 修改数据库当前机房
        models.SwitchDB.objects.filter(name=business_name).update(
            current_idc=models.IDC.objects.get(name=switch_idc)
        )
        # 日志
        logger.info('更新数据库-当前机房更改为=>%s' % switch_idc)

        ret_data = dict(rc=0, success=[])
        for mip, sip in slave_master_ip_mapping.items():
            admin_db_config['host'] = mip
            master_em = ExecMysql(**admin_db_config)
            master_info = master_em.show_master_status()
            admin_db_config['host'] = sip
            slave_em = ExecMysql(**admin_db_config)
            slave_info = slave_em.show_slave_status()
            ret_data['success'].append((master_info, slave_info))
        # 日志
        logger.info(json.dumps(ret_data, indent=4))

        # 分发配置文件

        # 设置可写
        for ip in master_mysql_hosts + slave_mysql_hosts:
            admin_db_config['host'] = ip
            em = ExecMysql(**admin_db_config)
            em.set_read_only(read_only=0)
        return JsonResponse(ret_data, safe=False)


class DataListViewSet(LoginRequiredMixin, viewsets.ModelViewSet):
    queryset = models.SwitchDB.objects.all()
    serializer_class = serializers.SwitchDBSerializer


class TestView(LoginRequiredMixin, View):

    def get(self, request):
        # return JsonResponse({'message': 'hello wold'})
        return render(request, 'db_switch/test.html', locals())
