#!/usr/bin/env python
# _*_ coding: utf-8 _*_
"""
Name: update_host_info.py
Author: dengchao
Time: 2018/8/8 17:04
Illustration: 
"""

import sys
sys.path.append("/home/frank/project/giant_autoops/lib/python3.6/site-packages/")
import pymysql
import json
import os
from distinguish_ip import is_internal_ip
from mysql_cli import Mysql
import re


def get_all_host():
    # 获取入库资产IP
    db_config = {
        "host": "127.0.0.1",
        "port": 3306,
        "user": "giant",
        "password": "changmE$",
        "database": "giant_autoops"
    }
    db = Mysql(db_config)
    db.exe_sql("select private_ip1 from assets_asset")
    ip_list = []
    for ip in db.fetch_all():
        ip_list.append(ip[0])
    db.close()
    return ip_list


def insert_ip(all_ipv4=[]):
    # 获取的IP放入指定字段
    internal_ip = []
    public_ip = []
    for ip in all_ipv4:
        if is_internal_ip(ip):
            internal_ip.append(ip)
        else:
            public_ip.append(ip)
    private_ip2 = ""
    private_ip3 = ""
    if len(internal_ip) == 2:
        private_ip2 = internal_ip[0]
        private_ip3 = internal_ip[1]
    elif len(internal_ip) == 1:
        private_ip2 = internal_ip[0]
    return {
        "private_ip2": private_ip2,
        "private_ip3": private_ip3,
        "public_ip": ",".join(public_ip)
    }


def get_asset_type(flag):
    vm_flags = ["vmware", "virtualbox", "kvm", "openstack"]
    count = 0
    for vm_flag in vm_flags:
        if vm_flag in flag.lower():
            count += 1
    if count > 0:
        return {"asset_type": "vm"}
    else:
        return {"asset_type": "pm"}


def convert_disk_size(disk_size):
    try:
        size = re.search('\d\S\d*', disk_size).group()
        flag = disk_size.split()[-1]
        if flag == "TB":
            return {"disk": int(eval(size)*1024)}
        elif flag == "GB":
            return {"disk": int(eval(size))}

    except Exception as e:
        assert "failure: execute re.search, reason: %s" % e


base_path = "/data/tools/facts/"


def get_host_info(host_ip):
    # 封装数据
    data_path = os.path.join(base_path, host_ip)
    host_info = dict()
    fp = open(data_path, 'r')
    content = json.load(fp)
    # 判断主机是否连通
    if content.get("unreachable", False):
        status = 2
    else:
        status = 1
        host_info['hostname'] = content['ansible_facts']['ansible_hostname']
        host_info['os_type'] = '{} {}'.format(
            content['ansible_facts']['ansible_distribution'],
            content['ansible_facts']['ansible_distribution_version']
        )
        host_info['sn'] = content['ansible_facts']['ansible_product_serial']
        #
        host_info['private_ip1'] = host_ip
        all_ipv4 = content['ansible_facts']['ansible_all_ipv4_addresses']
        all_ipv4.remove(host_ip)
        all_ipv4 = insert_ip(all_ipv4)
        host_info['private_ip2'] = all_ipv4.get("private_ip2")
        host_info['private_ip3'] = all_ipv4.get("private_ip3")
        host_info['public_ip'] = all_ipv4.get("public_ip")
        #
        product_flag = content['ansible_facts']['ansible_product_name']
        host_info['asset_type'] = get_asset_type(product_flag).get("asset_type")
        host_info['cpu'] = int(content['ansible_facts']['ansible_processor_vcpus'])
        host_info['memory'] = int(content['ansible_facts']['ansible_memory_mb']['real']['total'] / 1024)
        disk_size = content['ansible_facts']['ansible_devices']['sda']['size']
        host_info['disk'] = convert_disk_size(disk_size).get("disk", 0)

    host_info['status'] = status
    return host_info

def get_all_host_info(hosts_ip):
    hosts_info = dict()
    for host_ip in hosts_ip:
        host_info = get_host_info(host_ip)
        hosts_info[host_ip] = host_info
    return hosts_info


if __name__ == "__main__":
    hosts_list = ['172.30.101.210', '172.30.101.211', '172.30.101.22', '172.30.101.220', '172.30.101.221',
                  '172.30.101.222', '172.30.101.223','172.30.101.224', '172.30.101.225', '172.30.101.226',
                  '172.30.101.227', '172.30.101.228', '172.30.101.229', '172.30.101.23', '172.30.101.24']
    ret_info = get_all_host_info(hosts_list)
    print(json.dumps(ret_info, indent=4))
