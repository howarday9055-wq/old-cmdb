#!/usr/bin/env python
# -*- coding:utf-8 -*-

co_choices = {
    1: "aliyun",
    2: "tencent",
    3: "dnion",
    4: "jinshan",
    5: "unicom",
    6: "giant",
    7: "telecom",
    8: "mobile",
}

pod_records = {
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
    },
    "pay": {
        "css_class_select": "pay",
        "desc": "PAY | 端游充值系统",
        "css_class_color": "color-green",
        "idc_dict": {
            "jd": {
                "name_cn": "嘉定机房",
                "checked_list": []
            },
            "nh": {
                "name_cn": "南汇机房",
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
                "value": "211.159.201.117",
                "status": "Enable",
                "checked": "checked",
            },
            {
                "name_cn": "嘉定机房-默认-阿里BGP",
                "idc_line": "jd_default",
                "idc": "jd",
                "line": "default",
                "co": co_choices[1],
                "value": "101.132.95.42",
                "status": "Enable",
                "checked": "checked",
            },
            {
                "name_cn": "嘉定机房-默认-金山BGP",
                "idc_line": "jd_default",
                "idc": "jd",
                "line": "default",
                "co": co_choices[4],
                "value": "120.92.188.93",
                "status": "Enable",
                "checked": "checked",
            },
            {
                "name_cn": "南汇机房-默认-腾讯BGP",
                "idc_line": "nh_telecom",
                "idc": "nh",
                "line": "default",
                "co": co_choices[2],
                "value": "115.159.250.97",
                "status": "Enable",
                "checked": "checked",
            },
            {
                "name_cn": "南汇机房-默认-阿里BGP",
                "idc_line": "nh_default",
                "idc": "nh",
                "line": "default",
                "co": co_choices[1],
                "value": "101.132.221.77",
                "status": "Enable",
                "checked": "checked",
            }
        ]
    },
    "sdk.ball.pay.ztgame.com": {
        "css_class_select": "sdk-ball-pay",
        "desc": "SDK.BALL.PAY.ZTGAME.COM | 手游充值前端",
        "css_class_color": "color-green",
        "idc_dict": {
            "jd": {
                "name_cn": "嘉定机房",
                "checked_list": []
            },
            "nh": {
                "name_cn": "南汇机房",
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
            },
            "giant": {
                "name_cn": "巨人BGP",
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
                "value": "211.159.201.118",
                "status": "Enable",
                "checked": "checked",
            },
            {
                "name_cn": "嘉定机房-默认-阿里BGP",
                "idc_line": "jd_default",
                "idc": "jd",
                "line": "default",
                "co": co_choices[1],
                "value": "101.132.95.43",
                "status": "Enable",
                "checked": "checked",
            },
            {
                "name_cn": "嘉定机房-默认-金山BGP",
                "idc_line": "jd_default",
                "idc": "jd",
                "line": "default",
                "co": co_choices[4],
                "value": "120.92.188.94",
                "status": "Enable",
                "checked": "checked",
            },
            {
                "name_cn": "南汇机房-默认-腾讯BGP",
                "idc_line": "nh_telecom",
                "idc": "nh",
                "line": "default",
                "co": co_choices[2],
                "value": "115.159.250.96",
                "status": "Enable",
                "checked": "checked",
            },
            {
                "name_cn": "南汇机房-默认-巨人BGP",
                "idc_line": "nh_default",
                "idc": "nh",
                "line": "default",
                "co": co_choices[6],
                "value": "103.55.174.228",
                "status": "Enable",
                "checked": "checked",
            }
        ]
    },
    "sdk.m.pay.ztgame.com": {
        "css_class_select": "sdk-m-pay",
        "desc": "SDK.M.PAY.ZTGAME.COM | 手游充值前端",
        "css_class_color": "color-green",
        "idc_dict": {
            "jd": {
                "name_cn": "嘉定机房",
                "checked_list": []
            },
            "nh": {
                "name_cn": "南汇机房",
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
            },
            "giant": {
                "name_cn": "巨人BGP",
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
                "value": "211.159.201.119",
                "status": "Enable",
                "checked": "checked",
            },
            {
                "name_cn": "嘉定机房-默认-阿里BGP",
                "idc_line": "jd_default",
                "idc": "jd",
                "line": "default",
                "co": co_choices[1],
                "value": "101.132.95.44",
                "status": "Enable",
                "checked": "checked",
            },
            {
                "name_cn": "嘉定机房-默认-金山BGP",
                "idc_line": "jd_default",
                "idc": "jd",
                "line": "default",
                "co": co_choices[4],
                "value": "120.92.188.95",
                "status": "Enable",
                "checked": "checked",
            },
            {
                "name_cn": "南汇机房-默认-腾讯BGP",
                "idc_line": "nh_default",
                "idc": "nh",
                "line": "default",
                "co": co_choices[2],
                "value": "115.159.250.98",
                "status": "Enable",
                "checked": "checked",
            },
            {
                "name_cn": "南汇机房-默认-巨人BGP",
                "idc_line": "nh_default",
                "idc": "nh",
                "line": "default",
                "co": co_choices[6],
                "value": "103.55.174.229",
                "status": "Enable",
                "checked": "checked",
            }
        ]
    },
    "sdkbg.m.pay.ztgame.com": {
        "css_class_select": "sdkbg-m-pay",
        "desc": "SDKBG.M.PAY.ZTGAME.COM | 手游充值后端",
        "css_class_color": "color-green",
        "idc_dict": {
            "jd": {
                "name_cn": "嘉定机房",
                "checked_list": []
            },
            "nh": {
                "name_cn": "南汇机房",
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
            },
            "giant": {
                "name_cn": "巨人BGP",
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
                "value": "211.159.201.119",
                "status": "Enable",
                "checked": "checked",
            },
            {
                "name_cn": "嘉定机房-默认-阿里BGP",
                "idc_line": "jd_default",
                "idc": "jd",
                "line": "default",
                "co": co_choices[1],
                "value": "101.132.95.44",
                "status": "Enable",
                "checked": "checked",
            },
            {
                "name_cn": "嘉定机房-默认-金山BGP",
                "idc_line": "jd_default",
                "idc": "jd",
                "line": "default",
                "co": co_choices[4],
                "value": "120.92.188.95",
                "status": "Enable",
                "checked": "checked",
            },
            {
                "name_cn": "南汇机房-默认-腾讯BGP",
                "idc_line": "nh_default",
                "idc": "nh",
                "line": "default",
                "co": co_choices[2],
                "value": "115.159.250.98",
                "status": "Enable",
                "checked": "checked",
            },
            {
                "name_cn": "南汇机房-默认-巨人BGP",
                "idc_line": "nh_default",
                "idc": "nh",
                "line": "default",
                "co": co_choices[6],
                "value": "103.55.174.229",
                "status": "Enable",
                "checked": "checked",
            }
        ]
    },
    "gamm.ztgame.com": {
        "css_class_select": "gamm-ztgame-com",
        "desc": "GAMM.ZTGAME.COM | 账号管家下载页面",
        "css_class_color": "color-green",
        "idc_dict": {
            "jd": {
                "name_cn": "嘉定机房",
                "checked_list": []
            },
            "nh": {
                "name_cn": "南汇机房",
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
            },
            "telecom": {
                "name_cn": "电信",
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
                "value": "211.159.201.238",
                "status": "Enable",
                "checked": "checked",
            },
            {
                "name_cn": "嘉定机房-默认-阿里BGP",
                "idc_line": "jd_default",
                "idc": "jd",
                "line": "default",
                "co": co_choices[1],
                "value": "101.132.95.169",
                "status": "Enable",
                "checked": "checked",
            },
            {
                "name_cn": "南汇机房-默认-金山BGP",
                "idc_line": "nh_default",
                "idc": "nh",
                "line": "default",
                "co": co_choices[4],
                "value": "120.92.189.247",
                "status": "Enable",
                "checked": "checked",
            },
            {
                "name_cn": "南汇机房-默认-电信",
                "idc_line": "nh_default",
                "idc": "nh",
                "line": "default",
                "co": co_choices[7],
                "value": "101.226.182.26",
                "status": "Enable",
                "checked": "checked",
            }
        ]
    },
    "login.ztgame.com": {
        "css_class_select": "login-ztgame-com",
        "desc": "LOGIN.ZTGAME.COM | 统一登录",
        "css_class_color": "color-green",
        "idc_dict": {
            "jd": {
                "name_cn": "嘉定机房",
                "checked_list": []
            },
            "nh": {
                "name_cn": "南汇机房",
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
                "name_cn": "嘉定机房-默认-腾讯BGP",
                "idc_line": "jd_default",
                "idc": "jd",
                "line": "default",
                "co": co_choices[2],
                "value": "211.159.201.205",
                "status": "Enable",
                "checked": "checked",
            },
            {
                "name_cn": "嘉定机房-默认-阿里BGP",
                "idc_line": "jd_default",
                "idc": "jd",
                "line": "default",
                "co": co_choices[1],
                "value": "101.132.95.5",
                "status": "Enable",
                "checked": "checked",
            },
            {
                "name_cn": "南汇机房-默认-腾讯BGP",
                "idc_line": "nh_default",
                "idc": "nh",
                "line": "default",
                "co": co_choices[2],
                "value": "115.159.248.184",
                "status": "Enable",
                "checked": "checked",
            },
            {
                "name_cn": "南汇机房-默认-阿里BGP",
                "idc_line": "nh_default",
                "idc": "nh",
                "line": "default",
                "co": co_choices[1],
                "value": "101.132.221.68",
                "status": "Enable",
                "checked": "checked",
            }
        ]
    },
    "reg.ztgame.com": {
        "css_class_select": "reg-ztgame-com",
        "desc": "REG.ZTGAME.COM | 账号注册",
        "css_class_color": "color-green",
        "idc_dict": {
            "jd": {
                "name_cn": "嘉定机房",
                "checked_list": []
            },
            "nh": {
                "name_cn": "南汇机房",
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
            "telecom": {
                "name_cn": "电信",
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
                "value": "211.159.201.162",
                "status": "Enable",
                "checked": "checked",
            },
            {
                "name_cn": "嘉定机房-默认-阿里BGP",
                "idc_line": "jd_default",
                "idc": "jd",
                "line": "default",
                "co": co_choices[1],
                "value": "101.132.95.2",
                "status": "Enable",
                "checked": "checked",
            },
            {
                "name_cn": "南汇机房-默认-腾讯BGP",
                "idc_line": "nh_default",
                "idc": "nh",
                "line": "default",
                "co": co_choices[2],
                "value": "115.159.250.99",
                "status": "Enable",
                "checked": "checked",
            },
            {
                "name_cn": "南汇机房-默认-阿里BGP",
                "idc_line": "nh_default",
                "idc": "nh",
                "line": "default",
                "co": co_choices[1],
                "value": "101.132.221.69",
                "status": "Enable",
                "checked": "checked",
            },
            {
                "name_cn": "南汇机房-默认-电信",
                "idc_line": "nh_default",
                "idc": "nh",
                "line": "default",
                "co": co_choices[7],
                "value": "101.226.182.18",
                "status": "Enable",
                "checked": "checked",
            }
        ]
    },
    "my.ztgame.com": {
        "css_class_select": "my-ztgame-com",
        "desc": "MY.ZTGAME.COM | 账号管理",
        "css_class_color": "color-green",
        "idc_dict": {
            "jd": {
                "name_cn": "嘉定机房",
                "checked_list": []
            },
            "nh": {
                "name_cn": "南汇机房",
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
                "value": "211.159.201.161",
                "status": "Enable",
                "checked": "checked",
            },
            {
                "name_cn": "嘉定机房-默认-阿里BGP",
                "idc_line": "jd_default",
                "idc": "jd",
                "line": "default",
                "co": co_choices[1],
                "value": "101.132.95.4",
                "status": "Enable",
                "checked": "checked",
            },
            {
                "name_cn": "南汇机房-默认-腾讯BGP",
                "idc_line": "nh_default",
                "idc": "nh",
                "line": "default",
                "co": co_choices[2],
                "value": "115.159.248.182",
                "status": "Enable",
                "checked": "checked",
            },
            {
                "name_cn": "南汇机房-默认-金山BGP",
                "idc_line": "nh_default",
                "idc": "nh",
                "line": "default",
                "co": co_choices[4],
                "value": "120.92.188.132",
                "status": "Enable",
                "checked": "checked",
            }
        ]
    },
    "nocaptcha.ztgame.com": {
        "css_class_select": "nocaptcha-ztgame-com",
        "desc": "NOCAPTCHA.ZTGAME.COM | 验证码系统",
        "css_class_color": "color-green",
        "idc_dict": {
            "jd": {
                "name_cn": "嘉定机房",
                "checked_list": []
            },
            "nh": {
                "name_cn": "南汇机房",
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
                "value": "211.159.201.203",
                "status": "Enable",
                "checked": "checked",
            },
            {
                "name_cn": "嘉定机房-默认-阿里BGP",
                "idc_line": "jd_default",
                "idc": "jd",
                "line": "default",
                "co": co_choices[1],
                "value": "101.132.95.3",
                "status": "Enable",
                "checked": "checked",
            },
            {
                "name_cn": "南汇机房-默认-腾讯BGP",
                "idc_line": "nh_default",
                "idc": "nh",
                "line": "default",
                "co": co_choices[2],
                "value": "115.159.248.183",
                "status": "Enable",
                "checked": "checked",
            },
            {
                "name_cn": "南汇机房-默认-金山BGP",
                "idc_line": "nh_default",
                "idc": "nh",
                "line": "default",
                "co": co_choices[4],
                "value": "120.92.188.133",
                "status": "Enable",
                "checked": "checked",
            }
        ]
    },
    "3rd.login.ztgame": {
        "css_class_select": "3rd-login-ztgame",
        "desc": "3RD.LOGIN.ZTGAME | 第三方登录",
        "css_class_color": "color-green",
        "idc_dict": {
            "jd": {
                "name_cn": "嘉定机房",
                "checked_list": []
            },
            "nh": {
                "name_cn": "南汇机房",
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
                "name_cn": "嘉定机房-默认-腾讯BGP",
                "idc_line": "jd_default",
                "idc": "jd",
                "line": "default",
                "co": co_choices[2],
                "value": "211.159.201.206",
                "status": "Enable",
                "checked": "checked",
            },
            {
                "name_cn": "嘉定机房-默认-阿里BGP",
                "idc_line": "jd_default",
                "idc": "jd",
                "line": "default",
                "co": co_choices[1],
                "value": "101.132.95.6",
                "status": "Enable",
                "checked": "checked",
            },
            {
                "name_cn": "南汇机房-默认-腾讯BGP",
                "idc_line": "nh_default",
                "idc": "nh",
                "line": "default",
                "co": co_choices[2],
                "value": "115.159.248.185",
                "status": "Enable",
                "checked": "checked",
            },
            {
                "name_cn": "南汇机房-默认-阿里BGP",
                "idc_line": "nh_default",
                "idc": "nh",
                "line": "default",
                "co": co_choices[1],
                "value": "101.132.221.70",
                "status": "Enable",
                "checked": "checked",
            }
        ]
    },
    "zcsdk.ztgame.com": {
        "css_class_select": "zcsdk-ztgame-com",
        "desc": "ZCSDK.ZTGAME.COM | 征程/大主宰验证SDK",
        "css_class_color": "color-green",
        "idc_dict": {
            "jd": {
                "name_cn": "嘉定机房",
                "checked_list": []
            },
            "zr": {
                "name_cn": "真如机房",
                "checked_list": []
            },
            "nh": {
                "name_cn": "南汇机房",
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
                "name_cn": "嘉定机房-默认-阿里BGP",
                "idc_line": "jd_default",
                "idc": "jd",
                "line": "default",
                "co": co_choices[1],
                "value": "101.132.95.41",
                "status": "Enable",
                "checked": "checked",
            },
            {
                "name_cn": "嘉定机房-默认-金山BGP",
                "idc_line": "jd_default",
                "idc": "jd",
                "line": "default",
                "co": co_choices[4],
                "value": "120.92.188.71",
                "status": "Enable",
                "checked": "checked",
            },
            {
                "name_cn": "真如机房-默认-腾讯BGP",
                "idc_line": "zr_default",
                "idc": "zr",
                "line": "default",
                "co": co_choices[2],
                "value": "115.159.249.252",
                "status": "Enable",
                "checked": "checked",
            },
            {
                "name_cn": "南汇机房-默认-腾讯BGP",
                "idc_line": "nh_default",
                "idc": "nh",
                "line": "default",
                "co": co_choices[2],
                "value": "115.159.248.185",
                "status": "Enable",
                "checked": "checked",
            },
            {
                "name_cn": "南汇机房-默认-阿里BGP",
                "idc_line": "nh_default",
                "idc": "nh",
                "line": "default",
                "co": co_choices[1],
                "value": "101.132.221.70",
                "status": "Enable",
                "checked": "checked",
            }
        ]
    },
    "bridge.qihu.ztgame.com": {
        "css_class_select": "bridge-qihu-ztgame-com",
        "desc": "BRIDGE.QIHU.ZTGAME.COM | 360战鼓bridge",
        "css_class_color": "color-green",
        "idc_dict": {
            "jd": {
                "name_cn": "嘉定机房",
                "checked_list": []
            },
            "nh": {
                "name_cn": "南汇机房",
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
                "name_cn": "嘉定机房-默认-腾讯BGP",
                "idc_line": "jd_default",
                "idc": "jd",
                "line": "default",
                "co": co_choices[2],
                "value": "211.159.201.242",
                "status": "Enable",
                "checked": "checked",
            },
            {
                "name_cn": "嘉定机房-默认-阿里BGP",
                "idc_line": "jd_default",
                "idc": "jd",
                "line": "default",
                "co": co_choices[1],
                "value": "101.132.95.40",
                "status": "Enable",
                "checked": "checked",
            },
            {
                "name_cn": "南汇机房-默认-腾讯BGP",
                "idc_line": "nh_default",
                "idc": "nh",
                "line": "default",
                "co": co_choices[2],
                "value": "115.159.250.94",
                "status": "Enable",
                "checked": "checked",
            },
            {
                "name_cn": "南汇机房-默认-阿里BGP",
                "idc_line": "nh_default",
                "idc": "nh",
                "line": "default",
                "co": co_choices[1],
                "value": "101.132.221.84",
                "status": "Enable",
                "checked": "checked",
            }
        ]
    },
}
