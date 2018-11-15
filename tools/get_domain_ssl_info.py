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
    hostname = "pay.ztgame.com"
    res = get_ssl_info(hostname)
    import json
    print(json.dumps(res, indent=4))