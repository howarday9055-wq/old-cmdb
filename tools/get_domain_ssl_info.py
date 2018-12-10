#!/usr/bin/env python
# _*_ coding: utf-8 _*_
"""
Name: get_domain_ssl_info.py
Author: Frank
Time: 2018/11/12 21:44
获取域名证书到期时间
"""

import socket
import ssl
import datetime
import subprocess
import re


def get_ssl_info_v2(hostname):
    cmd = 'curl https://%s --connect-timeout 10 -v -s'
    try:
        res = subprocess.Popen(cmd % hostname, shell=True, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
        stdout, stderr = res.communicate(timeout=5)
        result = stderr.decode('utf-8')
        r = re.search('expire date: .*', result, re.I)
        expire_date_str = r.group().split(": ")[1]
        expire_date = datetime.datetime.strptime(expire_date_str, '%b %d %H:%M:%S %Y %Z')
        expire_date_formatted = expire_date.strftime("%Y-%m-%d %H:%M:%S")
        now_date = datetime.datetime.now()
        expire_days = (expire_date - now_date).days
        return {
            "RC": 0,
            "DomainName": hostname,
            "ExpireTime": expire_date_formatted,
            "ExpireDays": expire_days
        }
    except Exception as e:
        return {
            "RC": 1,
            "DomainName": hostname,
            "Error": e
        }



def get_ssl_info(hostname):
    s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)

    # 创建带有默认设置的SSLContext对象
    ssl_context = ssl.create_default_context()

    # 返回SSLSocket对象
    ssl_socket = ssl_context.wrap_socket(s, server_hostname=hostname)
    ssl_socket.settimeout(3)
    try:
        ssl_socket.connect((hostname, 443))
        # 返回证书中数据的格式化版本
        ssl_data = ssl_socket.getpeercert(binary_form=False)
        # 格式化时间
        expire_time_raw = ssl_data['notAfter']
        expire_time = datetime.datetime.strptime(expire_time_raw, '%b %d %H:%M:%S %Y %Z')
        expire_time_formatted = expire_time.strftime("%Y-%m-%d %H:%M:%S")
        now_time = datetime.datetime.now()
        # 还有多少天到期
        expire_days = (expire_time - now_time).days

        return {
            "RC": 0,
            "DomainName": hostname,
            "ExpireTime": expire_time_formatted,
            "ExpireDays": expire_days
        }
    except Exception as e:
        return {
            "RC": 1,
            "DomainName": hostname,
            "Error": e
        }


if __name__ == "__main__":
    hostname = "qianjun-360.ztgame.com"
    # res = get_ssl_info(hostname)
    res = get_ssl_info_v2(hostname)
    import json
    print(json.dumps(res, indent=4))