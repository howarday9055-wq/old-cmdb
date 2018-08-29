#!/usr/bin/env python
# -*- coding:utf-8 -*-

co_choices = {
    1: "aliyun",
    2: "tencent",
    3: "dnion",
    4: "jinshan",
    5: "unicom"
}

ali_records_line = {
    "pay.sdk": {
        "css_class_select": "pay-sdk",
        "desc": "PAY.SDK | 充值系统",
        "css_class_color": "color-green",
        "co_dict": {
            "tencent": {
                "name_cn": "腾讯BGP",
                "checked_list": []
            },
            "aliyun": {
                "name_cn": "阿里BGP",
                "checked_list": []
            },
            "dnion": {
                "name_cn": "帝联BGP",
                "checked_list": []
            },
            "unicom": {
                "name_cn": "联通",
                "checked_list": []
            }
        },
        "records": [
            {
                "name_cn": "阿里BGP-默认-嘉定机房",
                "idc": "jd",
                "line": "default",
                "co": co_choices[1],
                "value": "101.132.95.164",
                "status": "Enable",
                "checked": "checked",
            },
            {
                "name_cn": "腾讯BGP-默认-嘉定机房",
                "idc": "jd",
                "line": "default",
                "co": co_choices[2],
                "value": "211.159.201.249",
                "status": "Enable",
                "checked": "checked",
            },
            {
                "name_cn": "腾讯BGP-默认-杨浦机房",
                "idc": "yp",
                "line": "default",
                "co": co_choices[2],
                "value": "115.159.252.196",
                "status": "Enable",
                "checked": "checked",
            },
            {
                "name_cn": "腾讯BGP-移动-杨浦机房",
                "idc": "yp",
                "line": "mobile",
                "co": co_choices[2],
                "value": "115.159.252.196",
                "status": "Enable",
                "checked": "checked",
            },
            {
                "name_cn": "金山BGP-默认-杨浦机房",
                "idc": "yp",
                "line": "mobile",
                "co": co_choices[4],
                "value": "120.92.189.188",
                "status": "Enable",
                "checked": "checked",
            },
            {
                "name_cn": "金山BGP-移动-杨浦机房",
                "idc": "yp",
                "line": "mobile",
                "co": co_choices[4],
                "value": "120.92.189.188",
                "status": "Enable",
                "checked": "checked",
            },
            {
                "name_cn": "帝联BGP-联通-北京机房",
                "idc": "bj",
                "line": "unicom",
                "co": co_choices[3],
                "value": "118.194.32.6",
                "status": "Enable",
                "checked": "checked",
            },
            {
                "name_cn": "联通-联通-北京机房",
                "idc": "bj",
                "line": "unicom",
                "co": co_choices[5],
                "value": "202.108.53.91",
                "status": "Enable",
                "checked": "checked",
            }
        ]
    }
}
