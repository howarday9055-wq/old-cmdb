#!/usr/bin/env python
# -*- coding:utf-8 -*-

class_color = {
    "jd": "color-green",
    "yp": "color-blue",
    "bj": "color-orange",
}

co_choices = ("aliyun", "tencent", "dnion", "jinshan", "unicom")

pod_record_info_idc = {
    "beacon.ztgame": {
        "class_css": "beacon-ztgame",
        "desc": "BEACON.ZTGAME | 广告数据系统",
        "records": [
            {
                "name_cn": "嘉定机房-默认-腾讯BGP",
                "idc_line": "jd_default",
                "idc": "jd",
                "line": "default",
                "co": co_choices[1],
                "value": "211.159.201.247",
                "status": "Enable",
                "checked": "checked",
                "class_color": class_color["jd"]
            },
            {
                "name_cn": "杨浦机房-电信-腾讯BGP",
                "idc_line": "yp_telecom",
                "idc": "yp",
                "line": "telecom",
                "co": co_choices[1],
                "value": "115.159.252.247",
                "status": "Enable",
                "checked": "checked",
                "class_color": class_color["yp"]
            }
        ]
    }
}

pod_record_info_line = {}
