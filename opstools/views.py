from django.shortcuts import render
from django.http import HttpResponse, JsonResponse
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
from opstools.dnssdk.ali_records_info import ali_record_info_idc, ali_record_info_line
from opstools.dnssdk.pod_records_info import pod_record_info_idc, pod_record_info_line
import string
import random
import datetime
import redis
import logging
from opstools.models import *
from django.contrib.auth.models import User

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
            idc=kwargs.get("idc"),
            line=kwargs.get("line"),
            value=kwargs.get("value"),
            log_content=log_content,
            operator=User.objects.get(username=request.user.username)
        )
        ins.save()
        return_data = {
            "ret_code": 10,
            "msg": "操作dns日志记录成功"
        }
    except Exception as e:
        return_data = {
            "ret_code": 11,
            "msg": "操作dns日志记录失败，原因：%s" % e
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
def switch_dns_idc_ali(request):
    if request.method == "GET":
        for rr in ali_record_info_idc.keys():
            # 从万网获取子域名所有记录
            sub_domain_records = describe_sub_domain_records(rr)['DomainRecords']['Record']
            for record in sub_domain_records:
                record_id = record["RecordId"]
                value = record["Value"]
                line = record["Line"]
                status = record["Status"].capitalize()
                ttl = record["TTL"]

                for local_record in ali_record_info_idc[rr]['records']:
                    # 和本地记录匹配并做相应更新
                    if local_record["line"] == line and local_record["value"] == value:
                        idc = local_record["idc"]
                        co = local_record["co"]
                        # 更新或创建 ali_record_info_idc 字典
                        local_record["status"] = status
                        checked = "checked" if status == "Enable" else ""
                        local_record["checked"] = checked
                        local_record["record_id"] = record_id
                        local_record["ttl"] = ttl

                        # 更新或创建 AliDNSPod
                        try:
                            ins = AliDNSPod.objects.update_or_create(
                                rr_name=rr, line=line, value=value,
                                defaults={
                                    "rr_name": rr,
                                    "record_id": record_id,
                                    "idc": idc,
                                    "line": line,
                                    "value": value,
                                    "status": status,
                                    "ttl": ttl,
                                    "co": co,
                                    "platform": "aliyun"
                                }
                            )
                            if ins[1]:
                                logger.info("(%s, %s, %s, %s, %s)，创建AliDNSPod成功" % (rr, value, idc, line, co))
                            else:
                                logger.info("(%s, %s, %s, %s, %s)，更新AliDNSPod成功" % (rr, value, idc, line, co))
                        except Exception as e:
                            logger.error("更新或创建AliDNSPod失败，原因：%s" % e)
        # ali_record_info_idc写入redis
        try:
            r = Redis_Cli()
            r.dump_json("ali_record_info_idc", ali_record_info_idc)
            logger.info("数据[ali_record_info_idc]写入redis成功")
        except Exception as e:
            logger.error("数据[ali_record_info_idc]写入redis失败，原因：%s" % e)

        # ali_record_info_idc写入文件
        fn = "ali_record_info_idc.json"
        _dump_file(ali_record_info_idc, fn)

        return render(request, "opstools/switch_dns_idc_ali.html", {"ali_record_info_idc": ali_record_info_idc})

    if request.method == "POST":
        idc_line = request.POST.get("idc_line", None)
        project = request.POST.get("project", None)
        status = request.POST.get("status", None)
        value = request.POST.get("value", None)

        ##
        if not idc_line or not project or not status or not value:
            return_data = {
                "return_code": 1,
                "msg": "POST提交数据失败",
                "data": {
                    "idc_line": idc_line,
                    "project": project,
                    "status": status,
                    "value": value
                }
            }
            logger.error(return_data)
            return JsonResponse(return_data)
        else:
            rr_name = project.split("|")[0].strip().lower()
            idc = idc_line.split("_")[0]
            line = idc_line.split("_")[1]

            # 至少保证有一条默认(default)记录属于ENABLE状态
            enable_count = 0
            records = describe_sub_domain_records(rr_name)['DomainRecords']['Record']
            for record in records:
                if record["Status"].lower() == "enable" and record["Line"].lower() == "default":
                    enable_count += 1
            if "default" in idc_line and enable_count <= 1 and status == "false":
                return_data = {
                    "return_code": 1,
                    "msg": "%s 只剩一条默认解析记录处于ENABLE状态，禁止关闭！" % rr_name
                }

                # 记录操作日志
                log_content = "执行关闭，返回：%s" % return_data["msg"]
                result = _save_model(request, OperatorLog, log_content, rr_name=rr_name, idc=idc, line=line,
                                     value=value)
                logger.info(result["msg"]) if result["ret_code"] == 10 else logger.error(result["msg"])
                return JsonResponse(return_data)

            if status == "true":
                status = "ENABLE".capitalize()
            elif status == "false":
                status = "DISABLE".capitalize()

            # 获取redis缓存数据
            r = Redis_Cli()
            redis_data = r.load_json("ali_record_info_idc")
            msg = "更改成%s状态没有成功" % status
            if not redis_data or not isinstance(redis_data, dict):
                logger.error("获取Redis(ali_record_info_idc)缓存数据出错了")
                logger.error(redis_data)

                # 获取本地缓存数据
                with open("/data/giant/switch_dns/ali_record_info_idc.json", 'r') as f:
                    local_data = json.load(f)

                record_id = ""
                for local_record in local_data[rr_name]['records']:
                    if local_record["idc"] == idc \
                            and local_record["line"] == line \
                            and local_record["value"] == value:
                        record_id = local_record["record_id"]
                        logger.info("local->record_id: %s" % record_id)
                confirm_status = describe_domain_record_info(record_id)['Status']
                if status == confirm_status.capitalize():
                    msg = "记录%s(%s)已经是【%s】状态" % (rr_name, idc_line, confirm_status)
                    logger.warning(msg)
                elif confirm_status != "":
                    set_result = set_domain_record_status(record_id, status)
                    msg = "记录%s(%s)成功设置为【%s】状态" % (rr_name, idc_line, set_result["Status"])
                    logger.info(msg)

            else:
                record_id = ""
                for redis_record in redis_data[rr_name]["records"]:
                    if redis_record["idc"] == idc \
                            and redis_record["line"] == line \
                            and redis_record["value"] == value:
                        record_id = redis_record["record_id"]
                        logger.info("redis->record_id: %s" % record_id)
                confirm_status = describe_domain_record_info(record_id)['Status']
                if status == confirm_status.capitalize():
                    msg = "记录%s(%s)已经是【%s】状态" % (rr_name, idc_line, confirm_status)
                    logger.warning(msg)
                elif confirm_status != "":
                    set_result = set_domain_record_status(record_id, status)
                    msg = "记录%s(%s)成功设置为【%s】状态" % (rr_name, idc_line, set_result["Status"])
                    logger.info(msg)

            return_data = {
                "return_code": 0,
                "msg": msg
            }

            # 记录操作日志
            log_content = "执行%s操作，返回：%s" % (status, return_data["msg"])
            result = _save_model(request, OperatorLog, log_content, rr_name=rr_name, idc=idc, line=line,
                                 value=value)
            logger.info(result["msg"]) if result["ret_code"] == 10 else logger.error(result["msg"])

            return JsonResponse(return_data)


@login_required
def switch_dns_line_ali(request):
    pass


@login_required
def switch_dns_idc_pod(request):
    domain_name = "hmjz2.com"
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
        for rr in pod_record_info_idc.keys():
            # 从DNSPod获取子域名所有记录
            rl = RecordList(domain=domain_name, length=500, sub_domain=rr, record_type="A")
            sub_domain_records = rl()["records"]
            for record in sub_domain_records:
                record_id = record["id"]
                value = record["value"]
                line = line_choices[record["line"]]
                status = status_choices[record["enabled"]]
                ttl = record["ttl"]

                for local_record in pod_record_info_idc[rr]['records']:
                    # 和本地记录匹配并做相应更新
                    if local_record["line"] == line and local_record["value"] == value:
                        idc = local_record["idc"]
                        co = local_record["co"]
                        # 更新或创建 pod_record_info_idc 字典
                        local_record["status"] = status
                        checked = "checked" if status == "Enable" else ""
                        local_record["checked"] = checked
                        local_record["record_id"] = record_id
                        local_record["ttl"] = ttl

                        # 更新或创建 AliDNSPod
                        try:
                            ins = AliDNSPod.objects.update_or_create(
                                rr_name=rr, line=line, value=value,
                                defaults={
                                    "rr_name": rr,
                                    "record_id": record_id,
                                    "idc": idc,
                                    "line": line,
                                    "value": value,
                                    "status": status,
                                    "ttl": ttl,
                                    "co": co,
                                    "platform": "dnspod"
                                }
                            )
                            if ins[1]:
                                logger.info("(%s, %s, %s, %s, %s)，创建AliDNSPod成功" % (rr, value, idc, line, co))
                            else:
                                logger.info("(%s, %s, %s, %s, %s)，更新AliDNSPod成功" % (rr, value, idc, line, co))
                        except Exception as e:
                            logger.error("更新或创建AliDNSPod失败，原因：%s" % e)
        # pod_record_info_idc写入redis
        try:
            r = Redis_Cli()
            r.dump_json("pod_record_info_idc", pod_record_info_idc)
            logger.info("数据[pod_record_info_idc]写入redis成功")
        except Exception as e:
            logger.error("数据[pod_record_info_idc]写入redis失败，原因：%s" % e)
        # pod_record_info_idc写入文件
        fn = "pod_record_info_idc.json"
        _dump_file(pod_record_info_idc, fn)

        return render(request, "opstools/switch_dns_idc_pod.html", {"pod_record_info_idc": pod_record_info_idc})

    if request.method == "POST":
        if request.method == "POST":
            idc_line = request.POST.get("idc_line", None)
            project = request.POST.get("project", None)
            status = request.POST.get("status", None)
            value = request.POST.get("value", None)

            ##
            if not idc_line or not project or not status or not value:
                return_data = {
                    "return_code": 1,
                    "msg": "POST提交数据失败",
                    "data": {
                        "idc_line": idc_line,
                        "project": project,
                        "status": status,
                        "value": value
                    }
                }
                logger.error(return_data)
                return JsonResponse(return_data)
            else:
                rr_name = project.split("|")[0].strip().lower()
                idc = idc_line.split("_")[0]
                line = idc_line.split("_")[1]
                # 至少保证有一条默认(default)记录属于ENABLE状态
                enable_count = 0
                rl = RecordList(domain=domain_name, length=500, sub_domain=rr_name, record_type="A")
                records = rl()["records"]
                for record in records:
                    if status_choices[record["enabled"]] == "Enable" and line_choices[record["line"]] == "default":
                        enable_count += 1
                print(enable_count)
                if "default" in idc_line and enable_count <= 1 and status == "false":
                    return_data = {
                        "return_code": 1,
                        "msg": "%s 只剩一条默认解析记录处于ENABLE状态，禁止关闭！" % rr_name
                    }
                    # 记录操作日志
                    log_content = "执行关闭，返回：%s" % return_data["msg"]
                    result = _save_model(request, OperatorLog, log_content, rr_name=rr_name, idc=idc, line=line,
                                         value=value)
                    logger.info(result["msg"]) if result["ret_code"] == 10 else logger.error(result["msg"])
                    return JsonResponse(return_data)

                if status == "true":
                    status = "ENABLE".capitalize()
                elif status == "false":
                    status = "DISABLE".capitalize()

                    # 获取redis缓存数据
                r = Redis_Cli()
                redis_data = r.load_json("pod_record_info_idc")
                msg = "更改成%s状态没有成功" % status
                if not redis_data or not isinstance(redis_data, dict):
                    logger.error("获取Redis(ali_record_info_idc)缓存数据出错了")
                    logger.error(redis_data)

                    # 获取本地缓存数据
                    with open("/data/giant/switch_dns/pod_record_info_idc.json", 'r') as f:
                        local_data = json.load(f)

                    record_id = ""
                    for local_record in local_data[rr_name]['records']:
                        if local_record["idc"] == idc \
                                and local_record["line"] == line \
                                and local_record["value"] == value:
                            record_id = local_record["record_id"]
                            logger.info("local->record_id: %s" % record_id)
                    record_info = RecordInfo(record_id, domain="hmjz2.com")()
                    confirm_status = status_choices[record_info["record"]["enabled"]]
                    if status == confirm_status.capitalize():
                        msg = "记录%s(%s)已经是【%s】状态" % (rr_name, idc_line, confirm_status)
                        logger.warning(msg)
                    elif confirm_status != "":
                        set_result = RecordStatus(record_id=record_id, status=status.lower(), domain=domain_name)()
                        msg = "记录%s(%s)成功设置为【%s】状态" % (rr_name, idc_line, set_result["record"]["status"].capitalize())
                        logger.info(msg)

                else:
                    record_id = ""
                    for redis_record in redis_data[rr_name]["records"]:
                        if redis_record["idc"] == idc \
                                and redis_record["line"] == line \
                                and redis_record["value"] == value:
                            record_id = redis_record["record_id"]
                            logger.info("redis->record_id: %s" % record_id)
                    record_info = RecordInfo(record_id, domain="hmjz2.com")()
                    confirm_status = status_choices[record_info["record"]["enabled"]]
                    if status == confirm_status.capitalize():
                        msg = "记录%s(%s)已经是【%s】状态" % (rr_name, idc_line, confirm_status)
                        logger.warning(msg)
                    elif confirm_status != "":
                        set_result = RecordStatus(record_id=record_id, status=status.lower(), domain=domain_name)()
                        msg = "记录%s(%s)成功设置为【%s】状态" % (rr_name, idc_line, set_result["record"]["status"].capitalize())
                        logger.info(msg)

                return_data = {
                    "return_code": 0,
                    "msg": msg
                }

                # 记录操作日志
                log_content = "执行%s操作，返回：%s" % (status, return_data["msg"])
                result = _save_model(request, OperatorLog, log_content, rr_name=rr_name, idc=idc, line=line,
                                     value=value)
                logger.info(result["msg"]) if result["ret_code"] == 10 else logger.error(result["msg"])

                return JsonResponse(return_data)


@login_required
def switch_dns_line_pod(request):
    pass
