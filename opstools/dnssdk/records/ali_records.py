#!/usr/bin/env python
# -*- coding:utf-8 -*-

co_choices = {
    1: "aliyun",
    2: "tencent",
    3: "dnion",
    4: "jinshan",
    5: "unicom"
}

ali_records = {
    "frank.cn.test": {
        "css_class_select": "frank-cn-test",
        "desc": "FRANK.CN.TEST | 测试系统",
        "css_class_color": "color-green",
        "idc_dict": {
            "jd": {
                "name_cn": "嘉定机房",
                "checked_list": []
            },
            "yp": {
                "name_cn": "杨浦机房",
                "checked_list": []
            },
            "bj": {
                "name_cn": "北京机房",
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
            "dnion": {
                "name_cn": "帝联BGP",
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
                "value": "118.194.49.121",
                "status": "Enable",
                "checked": "checked",
            },
            {
                "name_cn": "杨浦机房-默认-腾讯BGP",
                "idc_line": "yp_default",
                "idc": "yp",
                "line": "default",
                "co": co_choices[2],
                "value": "222.73.155.135",
                "status": "Enable",
                "checked": "checked",
            },
            {
                "name_cn": "杨浦机房-移动-腾讯BGP",
                "idc_line": "yp_mobile",
                "idc": "yp",
                "line": "mobile",
                "co": co_choices[2],
                "value": "222.73.155.135",
                "status": "Enable",
                "checked": "checked",
            },
            {
                "name_cn": "北京机房-联通-帝联BGP",
                "idc_line": "bj_unicom",
                "idc": "bj",
                "line": "unicom",
                "co": co_choices[3],
                "value": "103.55.175.195",
                "status": "Enable",
                "checked": "checked",
            }
        ]
    },
    "pay.sdk": {
        "css_class_select": "pay-sdk",
        "desc": "PAY.SDK | 充值系统",
        "css_class_color": "color-green",
        "idc_dict": {
            "jd": {
                "name_cn": "嘉定机房",
                "checked_list": []
            },
            "yp": {
                "name_cn": "杨浦机房",
                "checked_list": []
            },
            "bj": {
                "name_cn": "北京机房",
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
            "dnion": {
                "name_cn": "帝联BGP",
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
                "value": "101.132.95.164",
                "status": "Enable",
                "checked": "checked",
            },
            {
                "name_cn": "杨浦机房-默认-腾讯BGP",
                "idc_line": "yp_default",
                "idc": "yp",
                "line": "default",
                "co": co_choices[2],
                "value": "115.159.252.196",
                "status": "Enable",
                "checked": "checked",
            },
            {
                "name_cn": "杨浦机房-移动-腾讯BGP",
                "idc_line": "yp_mobile",
                "idc": "yp",
                "line": "mobile",
                "co": co_choices[2],
                "value": "115.159.252.196",
                "status": "Enable",
                "checked": "checked",
            },
            {
                "name_cn": "北京机房-联通-帝联BGP",
                "idc_line": "bj_unicom",
                "idc": "bj",
                "line": "unicom",
                "co": co_choices[3],
                "value": "118.194.32.6",
                "status": "Enable",
                "checked": "checked",
            }
        ]
    },
    "passport-api.sdk": {
        "css_class_select": "passport-api-sdk",
        "desc": "PASSPORT-API.SDK | 巨人通行证",
        "css_class_color": "color-green",
        "idc_dict": {
            "jd": {
                "name_cn": "嘉定机房",
                "checked_list": []
            },
            "yp": {
                "name_cn": "杨浦机房",
                "checked_list": []
            },
            "bj": {
                "name_cn": "北京机房",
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
            "dnion": {
                "name_cn": "帝联BGP",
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
                "value": "101.132.95.164",
                "status": "Enable",
                "checked": "checked",
            },
            {
                "name_cn": "杨浦机房-默认-腾讯BGP",
                "idc_line": "yp_default",
                "idc": "yp",
                "line": "default",
                "co": co_choices[2],
                "value": "115.159.252.196",
                "status": "Enable",
                "checked": "checked",
            },
            {
                "name_cn": "杨浦机房-移动-腾讯BGP",
                "idc_line": "yp_mobile",
                "idc": "yp",
                "line": "mobile",
                "co": co_choices[2],
                "value": "115.159.252.196",
                "status": "Enable",
                "checked": "checked",
            },
            {
                "name_cn": "北京机房-联通-帝联BGP",
                "idc_line": "bj_unicom",
                "idc": "bj",
                "line": "unicom",
                "co": co_choices[3],
                "value": "118.194.32.6",
                "status": "Enable",
                "checked": "checked",
            }
        ]
    },
    "passport.sdk": {
        "css_class_select": "passport-sdk",
        "desc": "PASSPORT.SDK | 移动账号系统",
        "css_class_color": "color-green",
        "idc_dict": {
            "jd": {
                "name_cn": "嘉定机房",
                "checked_list": []
            },
            "yp": {
                "name_cn": "杨浦机房",
                "checked_list": []
            },
            "bj": {
                "name_cn": "北京机房",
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
            "dnion": {
                "name_cn": "帝联BGP",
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
                "value": "101.132.95.164",
                "status": "Enable",
                "checked": "checked",
            },
            {
                "name_cn": "杨浦机房-默认-腾讯BGP",
                "idc_line": "yp_default",
                "idc": "yp",
                "line": "default",
                "co": co_choices[2],
                "value": "115.159.252.196",
                "status": "Enable",
                "checked": "checked",
            },
            {
                "name_cn": "杨浦机房-移动-腾讯BGP",
                "idc_line": "yp_mobile",
                "idc": "yp",
                "line": "mobile",
                "co": co_choices[2],
                "value": "115.159.252.196",
                "status": "Enable",
                "checked": "checked",
            },
            {
                "name_cn": "北京机房-联通-帝联BGP",
                "idc_line": "bj_unicom",
                "idc": "bj",
                "line": "unicom",
                "co": co_choices[3],
                "value": "118.194.32.6",
                "status": "Enable",
                "checked": "checked",
            }
        ]
    },
    "channel.sdk": {
        "css_class_select": "channel-sdk",
        "desc": "CHANNEL.SDK | 渠道认证系统",
        "css_class_color": "color-green",
        "idc_dict": {
            "jd": {
                "name_cn": "嘉定机房",
                "checked_list": []
            },
            "yp": {
                "name_cn": "杨浦机房",
                "checked_list": []
            },
            "bj": {
                "name_cn": "北京机房",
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
            "dnion": {
                "name_cn": "帝联BGP",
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
                "value": "101.132.95.164",
                "status": "Enable",
                "checked": "checked",
            },
            {
                "name_cn": "杨浦机房-默认-腾讯BGP",
                "idc_line": "yp_default",
                "idc": "yp",
                "line": "default",
                "co": co_choices[2],
                "value": "115.159.252.196",
                "status": "Enable",
                "checked": "checked",
            },
            {
                "name_cn": "杨浦机房-移动-腾讯BGP",
                "idc_line": "yp_mobile",
                "idc": "yp",
                "line": "mobile",
                "co": co_choices[2],
                "value": "115.159.252.196",
                "status": "Enable",
                "checked": "checked",
            },
            {
                "name_cn": "北京机房-联通-帝联BGP",
                "idc_line": "bj_unicom",
                "idc": "bj",
                "line": "unicom",
                "co": co_choices[3],
                "value": "118.194.32.6",
                "status": "Enable",
                "checked": "checked",
            }
        ]
    },
    "plugin.sdk": {
        "css_class_select": "plugin-sdk",
        "desc": "PLUGIN.SDK | 激活码",
        "css_class_color": "color-green",
        "idc_dict": {
            "jd": {
                "name_cn": "嘉定机房",
                "checked_list": []
            },
            "yp": {
                "name_cn": "杨浦机房",
                "checked_list": []
            },
            "bj": {
                "name_cn": "北京机房",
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
            "dnion": {
                "name_cn": "帝联BGP",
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
                "value": "101.132.95.166",
                "status": "Enable",
                "checked": "checked",
            },
            {
                "name_cn": "杨浦机房-默认-腾讯BGP",
                "idc_line": "yp_default",
                "idc": "yp",
                "line": "default",
                "co": co_choices[2],
                "value": "115.159.252.191",
                "status": "Enable",
                "checked": "checked",
            },
            {
                "name_cn": "杨浦机房-移动-腾讯BGP",
                "idc_line": "yp_mobile",
                "idc": "yp",
                "line": "mobile",
                "co": co_choices[2],
                "value": "115.159.252.191",
                "status": "Enable",
                "checked": "checked",
            },
            {
                "name_cn": "北京机房-联通-帝联BGP",
                "idc_line": "bj_unicom",
                "idc": "bj",
                "line": "unicom",
                "co": co_choices[3],
                "value": "118.194.32.24",
                "status": "Enable",
                "checked": "checked",
            }
        ]
    },
    "stat.sdk": {
        "css_class_select": "stat-sdk",
        "desc": "STAT.SDK | 统计系统",
        "css_class_color": "color-green",
        "idc_dict": {
            "jd": {
                "name_cn": "嘉定机房",
                "checked_list": []
            },
            "yp": {
                "name_cn": "杨浦机房",
                "checked_list": []
            },
            "bj": {
                "name_cn": "北京机房",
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
            "dnion": {
                "name_cn": "帝联BGP",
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
                "value": "101.132.95.166",
                "status": "Enable",
                "checked": "checked",
            },
            {
                "name_cn": "杨浦机房-默认-腾讯BGP",
                "idc_line": "yp_default",
                "idc": "yp",
                "line": "default",
                "co": co_choices[2],
                "value": "115.159.252.191",
                "status": "Enable",
                "checked": "checked",
            },
            {
                "name_cn": "杨浦机房-移动-腾讯BGP",
                "idc_line": "yp_mobile",
                "idc": "yp",
                "line": "mobile",
                "co": co_choices[2],
                "value": "115.159.252.191",
                "status": "Enable",
                "checked": "checked",
            },
            {
                "name_cn": "北京机房-联通-帝联BGP",
                "idc_line": "bj_unicom",
                "idc": "bj",
                "line": "unicom",
                "co": co_choices[3],
                "value": "118.194.32.24",
                "status": "Enable",
                "checked": "checked",
            }
        ]
    }

}
