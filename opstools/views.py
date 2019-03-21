from django.shortcuts import render
from django.http import HttpResponse, JsonResponse
from django.views.decorators.clickjacking import xframe_options_exempt
from django.shortcuts import redirect
from django.urls import reverse
from rest_framework import viewsets
from opstools.serializers import GameIdSerializer
from opstools.models import GameId
from rest_framework.authentication import SessionAuthentication, BasicAuthentication
from django.contrib.auth.decorators import login_required
import json
from opstools.dnssdk.dnspod import *
from opstools.dnssdk.alidns import *
from opstools.dnssdk.records.ali_records import ali_records
from opstools.dnssdk.records.pod_records import pod_records
import string
import random
import datetime
import redis
import logging
import os
from opstools.models import *
from django.contrib.auth.models import User
from gpublish.models import MarkRelease
from assets.models import Project
from tools import allow_user_list

logger = logging.getLogger("assets")


# Create your views here.


class CsrfExemptSessionAuthentication(SessionAuthentication):
    def enforce_csrf(self, request):
        return


class GameIdViewSet(viewsets.ModelViewSet):
    queryset = GameId.objects.all()
    serializer_class = GameIdSerializer
    authentication_classes = (CsrfExemptSessionAuthentication, BasicAuthentication)


@login_required
def get_game_data(request):
    game_id_set = GameId.objects.all()
    game_id_dict = dict(data=[])
    for game in game_id_set:
        game_id_dict['data'].append({"id": game.id,
                                     "game_id": game.game_id,
                                     "game_name": game.game_name,
                                     "comments": game.comments, })
    return JsonResponse(game_id_dict, safe=False)


@login_required
def show_game_id(request):
    if request.method == "GET":
        return render(request, "opstools/show_game_id.html", locals())


@login_required
def add_game_id(request):
    if request.method == "GET":
        return render(request, "opstools/add_game_id.html", locals())

    if request.method == "POST":
        game_id = request.POST.get("game_id", None)
        game_name = request.POST.get("game_name", None)
        game_memo = request.POST.get("game_memo", None)
        game_set = GameId.objects.values_list("game_id")
        game_id_list = []
        for item in game_set:
            game_id_list.append(item[0])
        if int(game_id) in game_id_list:
            message = "要新增的游戏ID(%s)已经存在" % game_id
            return JsonResponse({"message": message, })
        else:
            GameId.objects.get_or_create(game_id=game_id, game_name=game_name, comments=game_memo)
            message = "游戏ID(%s)添加成功" % game_id
            return JsonResponse({"message": message, })


@login_required
def edit_game_id(request, gameid):
    if request.method == "GET":
        try:
            game_ins = GameId.objects.get(game_id=int(gameid))
        except Exception as e:
            message = e
        return render(request, "opstools/edit_game_id.html", locals())

    if request.method == "POST":
        game_id = request.POST.get("game_id", None)
        game_name = request.POST.get("game_name", None)
        game_memo = request.POST.get("game_memo", None)
        if game_memo == "没有备注":
            GameId.objects.filter(game_id=gameid).update(game_id=game_id, game_name=game_name)
        else:
            GameId.objects.filter(game_id=gameid).update(game_id=game_id, game_name=game_name, comments=game_memo)
        message = "游戏ID(%s)=>(%s)编辑成功" % (gameid, game_id)
        return JsonResponse({"message": message, })


@login_required
def del_game_id(request, gameid):
    if request.method == "GET":
        GameId.objects.filter(game_id=gameid).delete()
        message = "游戏ID(%s)删除成功" % gameid
        return JsonResponse({"message": message, })


@login_required
def mobile_index(request):
    if request.method == "GET":
        return render(request, "opstools/mobile_index.html", locals())


def _generate_suffix(length=5):
    part_a = datetime.datetime.now().strftime("%Y%m%d%H%M%S")
    part_b = "".join(random.sample(string.digits, length))
    return "{}_{}".format(part_a, part_b)


def _dump_file(data, fn):
    base_dir = "/data/giant/switch_dns"
    if not os.path.isdir(base_dir):
        os.makedirs(base_dir, mode=0o755)
    fp = os.path.join(base_dir, fn)
    with open(fp, 'w') as f:
        json.dump(data, f)
    logger.info("%s写入文件成功" % fn)


def _save_model(request, model_db, log_content, **kwargs):
    try:
        ins = model_db(
            rr_name=kwargs.get("rr_name"),
            idc=kwargs.get("idc", None),
            co=kwargs.get("co", None),
            line=kwargs.get("line"),
            value=kwargs.get("value"),
            log_content=log_content,
            operator=User.objects.get(username=request.user.username)
        )
        ins.save()
        return_data = {
            "ret_code": 10,
            "msg": "dns操作日志记录成功"
        }
    except Exception as e:
        return_data = {
            "ret_code": 11,
            "msg": "dns操作日志记录失败，原因：%s" % e
        }
    return return_data


class Redis_Cli(object):
    def __init__(self, host="127.0.0.1", port=6588, db=0):
        self.host = host
        self.port = port
        self.db = db
        self.conn = redis.StrictRedis(host=self.host, port=self.port, db=self.db)

    def dump_json(self, name, data_dict):
        if not isinstance(data_dict, dict):
            raise TypeError("'%s' must be 'dict' type" % data_dict)
        data_json = json.dumps(data_dict)
        self.conn.set(name, data_json)

    def load_json(self, name):
        data_raw = self.conn.get(name)
        return json.loads(data_raw.decode())


@login_required
def switch_dns_ali(request, flag):
    """阿里云(万网)平台DNS根据(机房、运营商)快速切换"""
    if request.user.username not in allow_user_list:
        return render(request, "gpublish/403.html", {"username": request.user.username})

    # GET请求
    if request.method == "GET":
        print(flag)
        if flag not in ["idc", "co"]:
            return HttpResponse("请求URL错误")

        flag_dict = ""
        if flag == "idc":
            flag_dict = "idc_dict"
        elif flag == "co":
            flag_dict = "co_dict"

        # 清空checked_list列表
        for k, v in ali_records.items():
            for ik, iv in v[flag_dict].items():
                iv["checked_list"] = []

        for rr in ali_records.keys():
            # 从万网获取子域名所有记录
            sub_domain_records = describe_sub_domain_records(rr)['DomainRecords']['Record']
            for record in sub_domain_records:
                record_id = record["RecordId"]
                value = record["Value"]
                line = record["Line"]
                status = record["Status"].capitalize()
                ttl = record["TTL"]

                for local_record in ali_records[rr]['records']:
                    # 和本地记录匹配并做相应更新(line和value确定一条记录)
                    if local_record["line"] == line and local_record["value"] == value:
                        # idc = local_record["idc"]
                        # co = local_record["co"]
                        flag_data = local_record[flag]
                        # 更新或创建 ali_record_info_idc 字典
                        local_record["status"] = status
                        checked = "checked" if status == "Enable" else ""
                        local_record["checked"] = checked
                        local_record["record_id"] = record_id
                        local_record["ttl"] = ttl

                        ali_records[rr][flag_dict][flag_data]["checked_list"].append(checked)
                        # logger.warning("{}=={}".format(rr, idc))
                        # logger.warning(ali_records[rr]["idc_dict"][idc]["checked_list"])
                        # 更新或创建 AliDNSPod
                        try:
                            ins = AliDNSPod.objects.update_or_create(
                                rr_name=rr, line=line, value=value,
                                defaults={
                                    "rr_name": rr,
                                    "record_id": record_id,
                                    "%s" % flag: flag_data,
                                    "line": line,
                                    "value": value,
                                    "status": status,
                                    "ttl": ttl,
                                    "platform": "aliyun"
                                }
                            )
                            if ins[1]:
                                logger.info("(%s, %s, %s, %s)，创建AliDNSPod成功" % (rr, value, flag_data, line))
                            else:
                                logger.info("(%s, %s, %s, %s)，更新AliDNSPod成功" % (rr, value, flag_data, line))
                        except Exception as e:
                            logger.error("更新或创建AliDNSPod失败，原因：%s" % e)

            # 机房中所有记录只要有一条记录，checkbox即显示为打开
            # 运营商所有记录只要有一条记录，checkbox即显示为打开
            for key, value in ali_records[rr][flag_dict].items():
                if len(value["checked_list"]) == 1:
                    ali_records[rr][flag_dict][key]["checked"] = value["checked_list"][0]
                else:
                    if "checked" in value["checked_list"]:
                        ali_records[rr][flag_dict][key]["checked"] = "checked"
                    else:
                        ali_records[rr][flag_dict][key]["checked"] = ""

        # ali_record_info_idc写入redis
        try:
            r = Redis_Cli()
            r.dump_json("ali_records", ali_records)
            logger.info("数据[ali_records]写入redis成功")
        except Exception as e:
            logger.error("数据[ali_records]写入redis失败，原因：%s" % e)

        # ali_record_info_idc写入文件
        fn = "ali_records.json"
        _dump_file(ali_records, fn)

        return render(request, "opstools/switch_dns_%s_ali.html" % flag, {"ali_records": ali_records})

    # POST请求
    if request.method == "POST":
        if flag not in ["idc", "co"]:
            return_data = {
                'return_code': 1,
                'msg': "POST请求URL错误"
            }
            return JsonResponse(return_data)

        if flag == "idc":
            flag_dict = "idc_dict"
        elif flag == "co":
            flag_dict = "co_dict"

        post_flag = request.POST.get(flag, None)
        project = request.POST.get("project", None)
        status = request.POST.get("status", None)

        if status == "true":
            status = "ENABLE".capitalize()
        elif status == "false":
            status = "DISABLE".capitalize()

        ##
        if not post_flag or not project or not status:
            return_data = {
                "return_code": 1,
                "msg": "POST提交数据失败",
                "data": {
                    flag: post_flag,
                    "project": project,
                    "status": status,
                }
            }
            logger.error(return_data)
            return JsonResponse(return_data)
        else:
            rr_name = project.split("|")[0].strip().lower()

            # 获取redis缓存数据
            r = Redis_Cli()
            redis_data = r.load_json("ali_records")
            msg = "更改成%s状态没有成功" % status
            if not redis_data or not isinstance(redis_data, dict):
                logger.error("获取Redis(ali_records)缓存数据出错了")
                logger.error(redis_data)

                # 获取本地缓存数据
                with open("/data/giant/switch_dns/ali_records.json", 'r') as f:
                    local_data = json.load(f)

                    # 至少保证有一条默认(default)记录的机房属于ENABLE状态
                    enable_count = 0
                    records = describe_sub_domain_records(rr_name)['DomainRecords']['Record']
                    for record in records:
                        if record["Status"].lower() == "enable" and record["Line"].lower() == "default":
                            enable_count += 1

                    record_id = []
                    line = []
                    for local_record in local_data[rr_name]['records']:
                        if local_record[flag] == post_flag:
                            record_id.append(local_record["record_id"])
                            line.append(local_record["line"])
                    if "default" in line and enable_count <= 1 and status == "Disable":
                        return_data = {
                            "return_code": 1,
                            "msg": "%s 只剩一条默认解析记录处于ENABLE状态，禁止关闭！" % rr_name
                        }
                        # 记录操作日志
                        log_content = "执行Disable操作，返回：%s" % return_data["msg"]
                        log_dict = {"rr_name": rr_name, flag: post_flag}
                        result = _save_model(request, OperatorLog, log_content, **log_dict)
                        logger.info(return_data['msg'] + "=>>%s" % post_flag)
                        logger.info(result["msg"]) if result["ret_code"] == 10 else logger.error(result["msg"])
                        return JsonResponse(return_data)
                    for record in record_id:
                        confirm_status = describe_domain_record_info(record)['Status']
                        if status == confirm_status.capitalize():
                            msg = "记录%s(%s)已经是【%s】状态" % (rr_name,
                                                         ali_records[rr_name][flag_dict][post_flag]['name_cn'],
                                                         confirm_status)
                            logger.warning(msg)
                        elif confirm_status != "":
                            set_result = set_domain_record_status(record, status)
                            msg = "记录%s(%s)成功设置为【%s】状态" % (rr_name,
                                                           ali_records[rr_name][flag_dict][post_flag]['name_cn'],
                                                           set_result["Status"])
                            logger.info(msg)

            else:
                # 至少保证有一条默认(default)记录的机房属于ENABLE状态
                enable_count = 0
                records = describe_sub_domain_records(rr_name)['DomainRecords']['Record']
                for record in records:
                    if record["Status"].lower() == "enable" and record["Line"].lower() == "default":
                        enable_count += 1

                record_id = []
                line = []
                for redis_record in redis_data[rr_name]["records"]:
                    if redis_record[flag] == post_flag:
                        record_id.append(redis_record["record_id"])
                        line.append(redis_record["line"])

                if "default" in line and enable_count <= 1 and status == "Disable":
                    return_data = {
                        "return_code": 1,
                        "msg": "%s 只剩一条默认解析记录处于ENABLE状态，禁止关闭！" % rr_name
                    }
                    # 记录操作日志
                    log_content = "执行Disable操作，返回：%s" % return_data["msg"]
                    log_dict = {"rr_name": rr_name, flag: post_flag}
                    result = _save_model(request, OperatorLog, log_content, **log_dict)
                    logger.info(return_data['msg'] + "=>>%s" % post_flag)
                    logger.info(result["msg"]) if result["ret_code"] == 10 else logger.error(result["msg"])
                    return JsonResponse(return_data)
                for record in record_id:
                    confirm_status = describe_domain_record_info(record)['Status']
                    if status == confirm_status.capitalize():
                        msg = "记录%s(%s)已经是【%s】状态" % (rr_name,
                                                     ali_records[rr_name][flag_dict][post_flag]['name_cn'],
                                                     confirm_status)
                        logger.warning(msg)
                    elif confirm_status != "":
                        set_result = set_domain_record_status(record, status)
                        msg = "记录%s(%s)成功设置为【%s】状态" % (rr_name,
                                                       ali_records[rr_name][flag_dict][post_flag]['name_cn'],
                                                       set_result["Status"])
                        logger.info(msg)

            return_data = {
                "return_code": 0,
                "msg": msg
            }

            # 记录操作日志
            log_content = "执行%s操作，返回：%s" % (status, return_data["msg"])
            log_dict = {"rr_name": rr_name, flag: post_flag}
            result = _save_model(request, OperatorLog, log_content, **log_dict)
            logger.info(result["msg"]) if result["ret_code"] == 10 else logger.error(result["msg"])

            return JsonResponse(return_data)


@login_required
def switch_dns_pod(request, flag):
    """腾讯云(DNSPod)平台DNS根据(机房、运营商)快速切换"""
    if request.user.username not in allow_user_list:
        return render(request, "gpublish/403.html", {"username": request.user.username})

    domain_name = "ztinfoga.com"
    line_choices = {
        "默认": "default",
        "移动": "mobile",
        "联通": "unicom",
        "电信": "telecom",
        "海外": "overseas",
        "教育网": "edu"
    }
    status_choices = {
        "1": "Enable",
        "0": "Disable"
    }
    if request.method == "GET":
        if flag not in ["idc", "co"]:
            return HttpResponse("请求URL错误")

        flag_dict = ""
        if flag == "idc":
            flag_dict = "idc_dict"
        elif flag == "co":
            flag_dict = "co_dict"

        # 清空checked_list列表
        for k, v in pod_records.items():
            for ik, iv in v[flag_dict].items():
                iv["checked_list"] = []

        for rr in pod_records.keys():
            # 从万网获取子域名所有记录
            rl = RecordList(domain=domain_name, length=500, sub_domain=rr, record_type="A")
            sub_domain_records = rl()["records"]
            for record in sub_domain_records:
                record_id = record["id"]
                value = record["value"]
                line = line_choices[record["line"]]
                status = status_choices[record["enabled"]]
                ttl = record["ttl"]

                for local_record in pod_records[rr]['records']:
                    # 和本地记录匹配并做相应更新(line和value确定一条记录)
                    if local_record["line"] == line and local_record["value"] == value:
                        # idc = local_record["idc"]
                        # co = local_record["co"]
                        flag_data = local_record[flag]
                        # 更新或创建 pod_record_info_idc 字典
                        local_record["status"] = status
                        checked = "checked" if status == "Enable" else ""
                        local_record["checked"] = checked
                        local_record["record_id"] = record_id
                        local_record["ttl"] = ttl

                        pod_records[rr][flag_dict][flag_data]["checked_list"].append(checked)
                        # logger.warning("{}=={}".format(rr, idc))
                        # logger.warning(pod_records[rr]["idc_dict"][idc]["checked_list"])
                        # 更新或创建 AliDNSPod
                        try:
                            ins = AliDNSPod.objects.update_or_create(
                                rr_name=rr, line=line, value=value,
                                defaults={
                                    "rr_name": rr,
                                    "record_id": record_id,
                                    "%s" % flag: flag_data,
                                    "line": line,
                                    "value": value,
                                    "status": status,
                                    "ttl": ttl,
                                    "platform": "aliyun"
                                }
                            )
                            if ins[1]:
                                logger.info("(%s, %s, %s, %s)，创建AliDNSPod成功" % (rr, value, flag_data, line))
                            else:
                                logger.info("(%s, %s, %s, %s)，更新AliDNSPod成功" % (rr, value, flag_data, line))
                        except Exception as e:
                            logger.error("更新或创建AliDNSPod失败，原因：%s" % e)

            # 机房中所有记录只要有一条记录，checkbox即显示为打开
            # 运营商所有记录只要有一条记录，checkbox即显示为打开
            for key, value in pod_records[rr][flag_dict].items():
                if len(value["checked_list"]) == 1:
                    pod_records[rr][flag_dict][key]["checked"] = value["checked_list"][0]
                else:
                    if "checked" in value["checked_list"]:
                        pod_records[rr][flag_dict][key]["checked"] = "checked"
                    else:
                        pod_records[rr][flag_dict][key]["checked"] = ""

        # ali_record_info_idc写入redis
        try:
            r = Redis_Cli()
            r.dump_json("pod_records", pod_records)
            logger.info("数据[pod_records]写入redis成功")
        except Exception as e:
            logger.error("数据[pod_records]写入redis失败，原因：%s" % e)

        # ali_record_info_idc写入文件
        fn = "pod_records.json"
        _dump_file(pod_records, fn)

        return render(request, "opstools/switch_dns_%s_pod.html" % flag, {"pod_records": pod_records})

    if request.method == "POST":
        if flag not in ["idc", "co"]:
            return_data = {
                'return_code': 1,
                'msg': "POST请求参数错误"
            }
            return JsonResponse(return_data)

        if flag == "idc":
            flag_dict = "idc_dict"
        elif flag == "co":
            flag_dict = "co_dict"

        post_flag = request.POST.get(flag, None)
        project = request.POST.get("project", None)
        status = request.POST.get("status", None)

        if status == "true":
            status = "ENABLE".capitalize()
        elif status == "false":
            status = "DISABLE".capitalize()

        ##
        if not post_flag or not project or not status:
            return_data = {
                "return_code": 1,
                "msg": "POST提交数据失败",
                "data": {
                    flag: post_flag,
                    "project": project,
                    "status": status,
                }
            }
            logger.error(return_data)
            return JsonResponse(return_data)
        else:
            rr_name = project.split("|")[0].strip().lower()

            # 获取redis缓存数据
            r = Redis_Cli()
            redis_data = r.load_json("pod_records")
            msg = "更改成%s状态没有成功" % status
            if not redis_data or not isinstance(redis_data, dict):
                logger.error("获取Redis(pod_records)缓存数据出错了")
                logger.error(redis_data)

                # 获取本地缓存数据
                with open("/data/giant/switch_dns/pod_records.json", 'r') as f:
                    local_data = json.load(f)

                    # 至少保证有一条默认(default)记录的机房属于ENABLE状态
                    enable_count = 0
                    rl = RecordList(domain=domain_name, length=500, sub_domain=rr_name, record_type="A")
                    records = rl()["records"]
                    for record in records:
                        if status_choices[record["enabled"]] == "Enable" and line_choices[record["line"]] == "default":
                            enable_count += 1

                    record_id = []
                    line = []
                    for local_record in local_data[rr_name]['records']:
                        if local_record[flag] == post_flag:
                            record_id.append(local_record["record_id"])
                            line.append(local_record["line"])
                    if "default" in line and enable_count <= 1 and status == "Disable":
                        return_data = {
                            "return_code": 1,
                            "msg": "%s 只剩一条默认解析记录处于ENABLE状态，禁止关闭！" % rr_name
                        }
                        # 记录操作日志
                        log_content = "执行Disable操作，返回：%s" % return_data["msg"]
                        log_dict = {"rr_name": rr_name, flag: post_flag}
                        result = _save_model(request, OperatorLog, log_content, **log_dict)
                        logger.info(return_data['msg'] + "=>>%s" % post_flag)
                        logger.info(result["msg"]) if result["ret_code"] == 10 else logger.error(result["msg"])
                        return JsonResponse(return_data)
                    for record in record_id:
                        record_info = RecordInfo(record, domain=domain_name)()
                        confirm_status = status_choices[record_info["record"]["enabled"]]
                        if status == confirm_status.capitalize():
                            msg = "记录%s(%s)已经是【%s】状态" % (rr_name,
                                                         pod_records[rr_name][flag_dict][post_flag]['name_cn'],
                                                         confirm_status)
                            logger.warning(msg)
                        elif confirm_status != "":
                            set_result = RecordStatus(record_id=record, status=status.lower(), domain=domain_name)()
                            msg = "记录%s(%s)成功设置为【%s】状态" % (rr_name,
                                                           pod_records[rr_name][flag_dict][post_flag]['name_cn'],
                                                           set_result["record"]["status"].capitalize())
                            logger.info(msg)

            else:
                # 至少保证有一条默认(default)记录的机房属于ENABLE状态
                enable_count = 0
                rl = RecordList(domain=domain_name, length=500, sub_domain=rr_name, record_type="A")
                records = rl()["records"]
                for record in records:
                    if status_choices[record["enabled"]] == "Enable" and line_choices[record["line"]] == "default":
                        enable_count += 1

                record_id = []
                line = []
                for redis_record in redis_data[rr_name]["records"]:
                    if redis_record[flag] == post_flag:
                        record_id.append(redis_record["record_id"])
                        line.append(redis_record["line"])

                if "default" in line and enable_count <= 1 and status == "Disable":
                    return_data = {
                        "return_code": 1,
                        "msg": "%s 只剩一条默认解析记录处于ENABLE状态，禁止关闭！" % rr_name
                    }
                    # 记录操作日志
                    log_content = "执行Disable操作，返回：%s" % return_data["msg"]
                    log_dict = {"rr_name": rr_name, flag: post_flag}
                    result = _save_model(request, OperatorLog, log_content, **log_dict)
                    logger.info(return_data['msg'])
                    logger.info(result["msg"]) if result["ret_code"] == 10 else logger.error(result["msg"])
                    return JsonResponse(return_data)
                for record in record_id:
                    record_info = RecordInfo(record, domain=domain_name)()
                    confirm_status = status_choices[record_info["record"]["enabled"]]
                    if status == confirm_status.capitalize():
                        msg = "记录%s(%s)已经是【%s】状态" % (rr_name,
                                                     pod_records[rr_name][flag_dict][post_flag]['name_cn'],
                                                     confirm_status)
                        logger.warning(msg)
                    elif confirm_status != "":
                        set_result = RecordStatus(record_id=record, status=status.lower(), domain=domain_name)()
                        msg = "记录%s(%s)成功设置为【%s】状态" % (rr_name,
                                                       pod_records[rr_name][flag_dict][post_flag]['name_cn'],
                                                       set_result["record"]["status"].capitalize())
                        logger.info(msg)

            return_data = {
                "return_code": 0,
                "msg": msg
            }

            # 记录操作日志
            log_content = "执行%s操作，返回：%s" % (status, return_data["msg"])
            log_dict = {"rr_name": rr_name, flag: post_flag}
            result = _save_model(request, OperatorLog, log_content, **log_dict)
            logger.info(result["msg"]) if result["ret_code"] == 10 else logger.error(result["msg"])

            return JsonResponse(return_data)


@xframe_options_exempt
def show_game_daily_report(request, dt):
    # 游戏昨日充值数据
    base_dir = "/data/report/"
    fp_payment_sum = os.path.join(base_dir, "payment_line_%s.json" % dt)
    with open(fp_payment_sum, 'r') as fp:
        payment_sum_dict = json.load(fp)
    payment_sum_dict.pop('x-date')

    # 充值金额
    # payment_sum_url = "/static/echarts/data/payment_line_%s.json" % dt
    payment_sum_url = "/report/payment_line_%s.json" % dt

    # 在线人数
    # online_player_url = "/static/echarts/data/online_player_%s.json" % dt
    online_player_url = "/report/online_player_%s.json" % dt

    # 风控拦截
    # risk_control_url = "/static/echarts/data/risk_per_%s.json" % dt
    risk_control_url = "/report/risk_per_%s.json" % dt

    # 端游注册人数
    # pc_register_count_url = '/static/echarts/data/dy_reginfo_%s.json' % dt
    pc_register_count_url = '/report/dy_reginfo_%s.json' % dt

    # 昨日发布版本统计
    publish_records = []
    yesterday = datetime.datetime(int(dt[0:4]), int(dt[4:6]), int(dt[-2:])) - datetime.timedelta(days=1)
    project_set = MarkRelease.objects.filter(finish_time__date=yesterday.date())
    for project in project_set:
        pro_name = project.m_project
        pro_cn_name = Project.objects.get(name=pro_name).cn_name
        sec_publisher = project.sec_publisher
        full_publisher = project.full_publisher
        notes = project.m_notes
        if not sec_publisher and not full_publisher:
            continue
        publisher = full_publisher if full_publisher else sec_publisher
        executor = User.objects.get(username=publisher).first_name
        publish_records.append({
            'project': pro_name,
            'cn_name': pro_cn_name,
            'publish_time': project.finish_time,
            'publisher': executor,
            'notes': notes
        })

    # ELK监控日报
    base_dir = "/data/report"
    nodes_data_fn = "es_nodes_data_" + dt + ".json"
    cluster_info_fn = "es_cluster_info_" + dt + ".json"
    indices_data_fn = "es_indices_data_" + dt + ".json"
    nodes_data = load_json_file(os.path.join(base_dir, nodes_data_fn))
    cluster_info = load_json_file(os.path.join(base_dir, cluster_info_fn))
    indices_data = load_json_file(os.path.join(base_dir, indices_data_fn))
    # 将键值中的点符号转换成下划线
    new_nodes_data = convert_dot(nodes_data)

    # 截取前20
    indices_data = indices_data[0:10]
    new_indices_data = convert_dot(indices_data)

    new_cluster_info = dict()
    # 节点数
    new_cluster_info['nodes'] = cluster_info['nodes']['count']['total']
    # 索引数
    new_cluster_info['indices'] = format(cluster_info['indices']['count'], ",")
    # 文档数(以千为单位)
    docs_count = cluster_info['indices']['docs']['count'] / 1000
    new_cluster_info['docs'] = format(round(docs_count), ',')
    # 存储大小
    disk_total_in_terabytes = cluster_info['nodes']['fs']['total_in_bytes'] / 1024 ** 4
    disk_avail_in_terabytes = cluster_info['nodes']['fs']['available_in_bytes'] / 1024 ** 4
    new_cluster_info['disk_total'] = round(disk_total_in_terabytes, 1)
    new_cluster_info['disk_avail'] = round(disk_avail_in_terabytes, 1)
    new_cluster_info['disk_used'] = round(disk_total_in_terabytes, 1) - round(disk_avail_in_terabytes, 1)

    return render(request, "opstools/show_game_daily_report.html", locals())


def load_json_file(fp):
    with open(fp, 'r') as f:
        content = json.load(f)
    return content


def convert_dot(data):
    # 将字典键值中的点符号转换成下划线
    new_data = []
    assert isinstance(data, list), "%s not list type" % data
    for item in data:
        assert isinstance(item, dict), "%s not dict type" % item
        tmp_dict = {}
        for k,v in item.items():
            if k == "docs.count":
                tmp_dict[k.replace(".", "_")] = format(int(v), ",")
            elif 'disk' in k or 'size' in k:
                tmp_dict[k.replace(".", "_")] = v.upper()
            else:
                tmp_dict[k.replace(".", "_")] = v
        new_data.append(tmp_dict)
    return new_data


@xframe_options_exempt
def show_elk_daily_report(request, dt):
    """独立页面展示"""
    base_dir = "/data/report"
    nodes_data_fn = "es_nodes_data_" + dt + ".json"
    cluster_info_fn = "es_cluster_info_" + dt + ".json"
    indices_data_fn = "es_indices_data_" + dt + ".json"
    nodes_data = load_json_file(os.path.join(base_dir, nodes_data_fn))
    cluster_info = load_json_file(os.path.join(base_dir, cluster_info_fn))
    indices_data = load_json_file(os.path.join(base_dir, indices_data_fn))
    # 将键值中的点符号转换成下划线
    new_nodes_data = convert_dot(nodes_data)

    # 截取前20
    indices_data = indices_data[0:10]
    new_indices_data = convert_dot(indices_data)

    new_cluster_info = dict()
    # 节点数
    new_cluster_info['nodes'] = cluster_info['nodes']['count']['total']
    # 索引数
    new_cluster_info['indices'] = format(cluster_info['indices']['count'], ",")
    # 文档数(以千为单位)
    docs_count = cluster_info['indices']['docs']['count'] / 1000
    new_cluster_info['docs'] = format(round(docs_count), ',')
    # 存储大小
    disk_total_in_terabytes = cluster_info['nodes']['fs']['total_in_bytes'] / 1024**4
    disk_avail_in_terabytes = cluster_info['nodes']['fs']['available_in_bytes'] / 1024**4
    new_cluster_info['disk_total'] = round(disk_total_in_terabytes, 1)
    new_cluster_info['disk_avail'] = round(disk_avail_in_terabytes, 1)
    new_cluster_info['disk_used'] = round(disk_total_in_terabytes, 1) - round(disk_avail_in_terabytes, 1)
    return render(request, "opstools/show_elk_daily_report.html", locals())


def get_elk_data(request):
    # 每天定时请求生成原始数据
    if request.method == "GET":
        # 获取原始数据
        from opstools.task import get_es_nodes_data, get_es_cluster_info, get_es_indices_data
        get_es_nodes_data()
        get_es_cluster_info()
        get_es_indices_data()
        return HttpResponse("OK")


from tools.get_domain_ssl_info import get_ssl_info_v2
from opstools.models import DomainSslInfo
@login_required
def show_domain_ssl_info(request):
    # 域名证书到期时间展示
    if request.method == "GET":
        domains_list = []
        # 从数据库中获取所有域名
        query_res = DomainSslInfo.objects.values_list('domain_name')
        for domain in query_res:
            domains_list.append(domain[0])
        for domain in domains_list:
            # 根据域名获取证书信息
            ret_ssl_info = get_ssl_info_v2(domain)
            if ret_ssl_info['RC'] == 0:
                # 获取成功并更新证书到期时间
                DomainSslInfo.objects.filter(domain_name=domain).update(
                    expire_time=ret_ssl_info['ExpireTime'],
                    expire_days=ret_ssl_info['ExpireDays']
                )
            elif ret_ssl_info['RC'] == 1:
                # 获取证书信息失败
                DomainSslInfo.objects.filter(domain_name=domain).update(remarks=ret_ssl_info['Error'])
        domains_info = DomainSslInfo.objects.all()
        return render(request, 'opstools/show_domain_ssl_info.html', locals())


@login_required
def add_domain_name(request):
    # 添加域名
    if request.method == "GET":
        return render(request, 'opstools/add_domain_name.html', locals())
    if request.method == "POST":
        domain = request.POST.get('domain_name')
        username_cn = User.objects.get(username=request.user.username).first_name
        # 域名存在，res[0]为查询到的对象，res[1]为True
        # 域名不存在，res[0]为创建的对象，res[1]为False
        res = DomainSslInfo.objects.get_or_create(domain_name=domain, defaults={'principal': username_cn})
        if res[1]:
            msg = "域名(%s)添加成功" % domain
        else:
            msg = "域名(%s)已经存在" % domain
        return JsonResponse({"message": msg})


from django.shortcuts import get_object_or_404
@login_required
def edit_domain_name(request, domain):
    # 修改域名
    if request.method == "GET":
        domain_info = get_object_or_404(DomainSslInfo, domain_name=domain)
        return render(request, 'opstools/edit_domain_name.html', locals())

    if request.method == "POST":
        # 当前登录者为之前域名负责人才有权限修改此域名
        username_cn = User.objects.get(username=request.user.username).first_name
        # 获取提交数据
        new_domain = request.POST.get('domain_name')
        new_principal = request.POST.get('principal')
        new_remarks = request.POST.get('remarks').lower()
        if new_remarks == "none":
            new_remarks = ''
        # 之前域名负责人
        old_principal = DomainSslInfo.objects.values_list('principal').filter(domain_name=domain)[0][0]
        if old_principal and username_cn not in old_principal.split(','):
            msg = "此域名的修改权限者是：%s" % old_principal
            icon = 0
            title = "警告"
        else:
            try:
                DomainSslInfo.objects.filter(domain_name=domain).update(
                    domain_name=new_domain,
                    principal=new_principal,
                    remarks=new_remarks
                )
                msg = "域名(%s)信息更新成功" % domain
                icon = 1
                title = "成功"
            except Exception as e:
                msg = "域名(%s)信息更新失败，原因：%s" % (domain, e)
                icon = 2
                title = "失败"
        return JsonResponse({'message': msg, 'icon': icon, 'title': title})


@login_required
def del_domain_name(request, domain):
    # 删除域名
    if request.method == "GET":
        # 当前登录者为域名负责人才有权限删除此域名
        username_cn = User.objects.get(username=request.user.username).first_name
        # 域名负责人
        principal = DomainSslInfo.objects.values_list('principal').filter(domain_name=domain)[0][0]
        if principal and username_cn not in principal.split(','):
            msg = "此域名的删除权限者是：%s" % principal
            icon = 0
            title = "警告"
        else:
            try:
                del_res = DomainSslInfo.objects.filter(domain_name=domain).delete()
                # DomainSslInfo.objects.filter(domain_name="www.amazon.com").delete()
                # 返回(1, {'opstools.DomainSslInfo': 1})
                if del_res[0] == 1:
                    msg = "域名(%s)删除成功" % domain
                    icon = 1
                    title = "成功"
                else:
                    msg = "域名(%s)已经删除" % domain
                    icon = 0
                    title = "提示"
            except Exception as e:
                msg = "域名()删除失败, 原因：%s" % (domain, e)
                icon = 2
                title = "失败"
        return JsonResponse({'message': msg, 'icon': icon, 'title': title})


from collections import defaultdict
from opstools.models import ContactInfo
from tools.sms_service import sms_default_config, send_sms


def send_sms_view(request):
    if request.method == "GET":
        mobile = request.GET.get('mobile')
        content = request.GET.get('content')
        send_sms(mobile, content, **sms_default_config)
        return HttpResponse('ok')


def domain_ssl_expire_notice():
    query_all = DomainSslInfo.objects.all()
    # 找出域名过期剩余天数少于90天的
    result_dict = defaultdict(dict)
    for item in query_all:
        if item.expire_days < 90:
            # 多个负责人，以逗号分隔
            result_dict[item.domain_name].update(
                expire_days=item.expire_days,
                principals=[],
                tel_list=[]
            )
            for i in item.principal.split(','):
                tel = ContactInfo.objects.get(username=i).telephone
                result_dict[item.domain_name]['principals'].append(i)
                result_dict[item.domain_name]['tel_list'].append(tel)
    for domain, value in result_dict.items():
        # 允许报警则发送告知短信
        if DomainSslInfo.objects.get(domain_name=domain).if_alarm:
            # 发送内容
            send_content = "域名 %s 证书有效期还剩余%s天，请%s先生及时处理！" % (domain, value['expire_days'], ", ".join(value['principals']))
            value['tel_list'].extend(['17621938005', '18017313900'])
            # 对所有负责人发送告知短信
            for tel in value['tel_list']:
                res = send_sms(tel, send_content, **sms_default_config)
                if res['RC'] == 1:
                    logging.error("域名证书短信发送失败：{'消息': %s, '负责人': %s, '原因': %s}" % (send_content, value['principals'], res['MSG']))
                else:
                    logging.info("域名证书短信发送成功：{'消息': %s, '负责人': %s, '原因': %s}" % (send_content, value['principals'], res['MSG']))


def update_domain_ssl_expiration_date():
    # 每天定时更新域名证书过期时间
    query_all = DomainSslInfo.objects.all()
    for item in query_all:
        expiration_dict = get_ssl_info_v2(item.domain_name)
        if expiration_dict['RC'] == 0:
            # 获取成功并更新证书到期时间
            DomainSslInfo.objects.filter(domain_name=item.domain_name).update(
                expire_time=expiration_dict['ExpireTime'],
                expire_days=expiration_dict['ExpireDays']
            )
        elif ret_ssl_info['RC'] == 1:
            # 获取证书信息失败
            DomainSslInfo.objects.filter(domain_name=item.domain_name).update(remarks=ret_ssl_info['Error'])
