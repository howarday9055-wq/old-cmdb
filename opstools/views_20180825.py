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
    f = open(fp, 'w')
    json.dump(data, f)
    f.close()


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
        # 根据平台(aliyun、dnspod)从数据库获取子域名名称
        rr_name_list = []
        query_set = AliDNSPod.objects.values_list("rr_name").filter(platform="aliyun").distinct()
        for ins in query_set:
            rr_name_list.append(ins[0])
        for rr in sorted(rr_name_list):
            # 从万网获取子域名所有记录
            sub_domain_records = describe_sub_domain_records(rr)['DomainRecords']['Record']
            for record in sub_domain_records:
                line = record["Line"]
                value = record["Value"]
                status = record["Status"].capitalize()
                record_id = record["RecordId"]
                ttl = record["TTL"]

                # 更新AliDNSPod
                checked = "checked" if status == "Enable" else ""
                try:
                    dns_ins = AliDNSPod.objects.filter(rr_name=rr).filter(line=line).filter(value=value)
                    dns_ins.update(
                        status=status,
                        checked=checked,
                        record_id=record_id,
                        ttl=ttl
                    )
                    logger.info("(%s=%s=%s=%s=%s)更新AliDNSPod成功" % (rr, dns_ins[0].idc, line, value, dns_ins[0].co))
                except Exception as e:
                    logger.error("更新AliDNSPod失败，原因：%s" % e)

                # 更新本地字典缓存
                result_key = ali_record_info_idc[rr][line + "_" + value]
                ali_record_info_idc[rr][result_key]["status"] = status
                if status == "Enable":
                    ali_record_info_idc[rr][result_key]["checked"] = "checked"
                else:
                    ali_record_info_idc[rr][result_key]["checked"] = ""
                ali_record_info_idc[rr][result_key]["record_id"] = record_id
                ali_record_info_idc[rr][result_key]["ttl"] = ttl
                ali_record_info_idc[rr][result_key]["line"] = line
                ali_record_info_idc[rr][result_key]["value"] = value
        try:
            r = Redis_Cli()
            r.dump_json("ali_record_info_idc", ali_record_info_idc)
            logger.info("数据[ali_record_info_idc]写入redis成功")
        except Exception as e:
            logger.error("数据[ali_record_info_idc]写入redis失败，原因：%s" % e)

        # 写入文件
        # suffix = _generate_suffix()
        fn = "ali_record_info_idc.json"
        _dump_file(ali_record_info_idc, fn)

        return render(request, "opstools/switch_dns_idc_ali.html", {"ali_record_info_idc": ali_record_info_idc})

    if request.method == "POST":
        idc_line = request.POST.get("idc_line", None)
        project = request.POST.get("project", None)
        status = request.POST.get("status", None)
        value = request.POST.get("value", None)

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
                    "msg": "只剩一条默认解析记录处于ENABLE状态，禁止关闭！"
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
            if not redis_data or not isinstance(redis_data, dict):
                logger.error("缓存数据出错了")
                logger.error(redis_data)

                # 获取本地缓存数据
                with open("/data/giant/switch_dns/ali_record_info_idc.json", 'r') as f:
                    local_data = json.load(f)
                record_id = local_data[rr_name][idc_line]["record_id"]
                confirm_status = describe_domain_record_info(record_id)['Status']
                if status == confirm_status.upper():
                    msg = "该记录(%s)已经是【%s】状态" % (idc_line, confirm_status)
                    logger.warning(msg)
                else:
                    set_result = set_domain_record_status(record_id, status)
                    msg = "该记录(%s)成功设置为【%s】状态" % (idc_line, set_result["Status"])
                    logger.info(msg)

            record_id = redis_data[rr_name][idc_line]["record_id"]
            confirm_status = describe_domain_record_info(record_id)['Status']
            if status == confirm_status:
                msg = "该记录(%s)已经是【%s】状态" % (idc_line, confirm_status)
                logger.warning(msg)
            else:
                set_result = set_domain_record_status(record_id, status)
                msg = "该记录(%s)成功设置为【%s】状态" % (idc_line, set_result["Status"])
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
    return render(request, "opstools/switch_dns_idc_pod.html", {"pod_record_info_idc": pod_record_info_idc})


@login_required
def switch_dns_line_pod(request):
    pass
