#/usr/bin/env python
# -*- coding: utf-8 *-*

"""
内网IP段
192.168.0.0 - 192.168.255.255
172.16.0.0 - 172.31.255.255
10.0.0.0 - 10.255.255.255
"""
# from functools import reduce

def ip_into_int(ip):
    return reduce(lambda x, y: (x << 8) + y, map(int, ip.split('.')))


def is_internal_ip(ip):
    ip = ip_into_int(ip)
    net_a = ip_into_int("10.255.255.255") >> 24
    net_b = ip_into_int("172.31.255.255") >> 20
    net_c = ip_into_int("192.168.255.255") >> 16
    return ip >> 24 == net_a or ip >> 20 == net_b or ip >> 16 == net_c

