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
sys.path.append("/home/frank/project/giant_autoops/giant_autoops/")
import json
import os
from tools import is_internal_ip
from tools import Mysql, Logger
from tools import render_template, sendemail
import requests
from requests.auth import HTTPBasicAuth
from urllib.parse import urljoin


logger = Logger("update_host", "/data/giant/logs/update_hosts.log")


def get_hosts_ip(flag=None):
    # 获取入库资产IP
    flags = [0, 1, 2, 3, 4]
    ip_list = []
    db_config = {
        "host": "127.0.0.1",
        "port": 3306,
        "user": "giant",
        "password": "changmE$",
        "database": "giant_autoops"
    }
    db = Mysql(**db_config)
    if flag is None:
        db.exe_sql("select private_ip1 from assets_asset")
        for ip in db.fetch_all():
            ip_list.append(ip[0])
    else:
        assert flag in flags, "flag must be in %s" % flags
        db.exe_sql("select private_ip1 from assets_asset where status=%s" % flag)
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
    private_ip2 = None
    private_ip3 = None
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


def get_disk_size(devices):
    # 获取磁盘大小
    disk_tb = 0
    disk_gb = 0
    disk_mb = 0
    for key in devices:
        disk_size = devices[key]['size']
        if disk_size.split()[-1] == "TB":
            disk_tb = (float(disk_size.split()[0])) * 1024
        elif disk_size.split()[-1] == "GB":
            disk_gb = float(disk_size.split()[0])
        elif disk_size.split()[-1] == "MB":
            disk_mb = (float(disk_size.split()[0])) / 1024
    disk_sum = disk_tb + disk_gb + disk_mb
    return {"disk": int(disk_sum)}


base_path = "/data/tools/facts/"


def get_host_info(host_ip):
    # 封装数据
    data_path = os.path.join(base_path, host_ip)
    host_info = dict()
    with open(data_path, 'r') as fp:
        content = json.load(fp)
    # 判断主机是否连通
    if content.get("unreachable", False):
        status = 2
    else:
        status = 0
        host_info['hostname'] = content['ansible_facts']['ansible_nodename']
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
        devices = content['ansible_facts']['ansible_devices']
        host_info['disk'] = get_disk_size(devices).get("disk", 0)
    host_info['status'] = status
    return host_info


def get_all_host_info(hosts_ip):
    hosts_info = dict()
    for host_ip in hosts_ip:
        host_info = get_host_info(host_ip)
        hosts_info[host_ip] = host_info
    return hosts_info


def requests_patch_host(host_ip):
    base_url = "http://cmdb.mobileztgame.com/new_assets/detail/"
    request_url = urljoin(base_url, host_ip) + "/"
    auth = HTTPBasicAuth("dengchao", "idcfrank5")
    data = get_host_info(host_ip)
    ret_data = requests.patch(request_url, data=data, auth=auth)
    status_code = ret_data.status_code
    if status_code == 200:
        print("\033[1;36m更新资产[%s]信息\033[0m" % host_ip)
        print(data)
    else:
        print("更新主机[%s]信息...失败，原因：%s" % (host_ip, ret_data.status_code))
        logger.error("更新主机[%s]信息...失败，原因：%s" % (host_ip, ret_data.text))


def request_post_host(host_ip):
    base_url = "http://cmdb.mobileztgame.com/new_assets/list/"
    auth = HTTPBasicAuth("dengchao", "idcfrank5")
    data = get_host_info(host_ip)
    ret_data = requests.post(base_url, data=data, auth=auth)
    status_code = ret_data.status_code
    if status_code == 200:
        print("\033[1;36m新增资产[%s]信息\033[0m" % host_ip)
        print(data)
    else:
        print("新增主机[%s]信息...失败，原因：%s" % (host_ip, ret_data.status_code))
        logger.error("新增主机[%s]信息...失败，原因：%s" % (host_ip, ret_data.text))

if __name__ == "__main__":
    all_hosts = get_hosts_ip()
    # print(hosts_list)
    # ret_info = get_all_host_info(hosts_list)
    # print(ret_info)
    # ret_info = get_host_info("10.10.100.11")
    # print(json.dumps(ret_info, indent=4))
    for host in all_hosts:
        print("\033[31m%s\033[0m" % host)
        requests_patch_host(host)
    requests.get("http://cmdb.mobileztgame.com/assets/assets_exception_report/")

