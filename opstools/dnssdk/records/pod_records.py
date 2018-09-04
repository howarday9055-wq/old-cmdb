#!/usr/bin/env python
# -*- coding:utf-8 -*-

co_choices = {
    1: "aliyun",
    2: "tencent",
    3: "dnion",
    4: "jinshan",
    5: "unicom"
}

pod_records = {
    "login.test": {
        "css_class_select": "login-test",
        "desc": "LOGIN.TEST | DNSPod切换测试",
        "css_class_color": "color-green",
        "idc_dict": {
            "jd": {
                "name_cn": "嘉定机房",
                "checked_list": []
            },
            "yp": {
                "name_cn": "杨浦机房",
                "checked_list": []
            }
        },
        "co_dict": {
            "tencent": {
                "name_cn": "腾讯BGP",
                "checked_list": []
            },
            "aliyun": {
                "name_cn": "阿里BGP",
                "checked_list": []
            }
        },
        "records": [
            {
                "name_cn": "嘉定机房-默认-阿里BGP",
                "idc_line": "jd_default",
                "idc": "jd",
                "line": "default",
                "co": co_choices[1],
                "value": "101.132.221.68",
                "status": "Enable",
                "checked": "checked",
            },
            {
                "name_cn": "杨浦机房-默认-腾讯BGP",
                "idc_line": "yp_default",
                "idc": "yp",
                "line": "default",
                "co": co_choices[2],
                "value": "101.132.95.5",
                "status": "Enable",
                "checked": "checked",
            },
            {
                "name_cn": "杨浦机房-移动-腾讯BGP",
                "idc_line": "yp_mobile",
                "idc": "yp",
                "line": "mobile",
                "co": co_choices[2],
                "value": "101.132.95.5",
                "status": "Enable",
                "checked": "checked",
            }
        ]
    },
    "beacon.ztgame": {
        "css_class_select": "beacon-ztgame",
        "desc": "BEACON.ZTGAME | 广告数据系统",
        "css_class_color": "color-green",
        "idc_dict": {
            "jd": {
                "name_cn": "嘉定机房",
                "checked_list": []
            },
            "yp": {
                "name_cn": "杨浦机房",
                "checked_list": []
            }
        },
        "co_dict": {
            "tencent": {
                "name_cn": "腾讯BGP",
                "checked_list": []
            },
            "aliyun": {
                "name_cn": "阿里BGP",
                "checked_list": []
            },
            "jinshan": {
                "name_cn": "金山BGP",
                "checked_list": []
            }
        },
        "records": [
            {
                "name_cn": "嘉定机房-默认-腾讯BGP",
                "idc_line": "jd_default",
                "idc": "jd",
                "line": "default",
                "co": co_choices[2],
                "value": "211.159.201.247",
                "status": "Enable",
                "checked": "checked",
            },
            {
                "name_cn": "嘉定机房-默认-阿里BGP",
                "idc_line": "jd_default",
                "idc": "jd",
                "line": "default",
                "co": co_choices[1],
                "value": "101.132.95.167",
                "status": "Enable",
                "checked": "checked",
            },
            {
                "name_cn": "杨浦机房-电信-腾讯BGP",
                "idc_line": "yp_telecom",
                "idc": "yp",
                "line": "telecom",
                "co": co_choices[2],
                "value": "115.159.252.247",
                "status": "Enable",
                "checked": "checked",
            },
            {
                "name_cn": "杨浦机房-默认-金山BGP",
                "idc_line": "yp_default",
                "idc": "yp",
                "line": "default",
                "co": co_choices[4],
                "value": "120.92.189.189",
                "status": "Enable",
                "checked": "checked",
            }
        ]
    }
}
