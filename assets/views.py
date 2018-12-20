# -*- coding: utf-8 -*-
from __future__ import unicode_literals

from django.shortcuts import render
from django.http import HttpResponse
from django.http import JsonResponse
from django.http import HttpResponseRedirect
from django.views.decorators.csrf import csrf_exempt
import json
from django.contrib.auth.models import User
from assets import models
from django.template import loader
from gpublish.task import sendemail
from django.shortcuts import get_object_or_404
from django.contrib.auth.decorators import login_required
from django.views.decorators.cache import cache_page
import re
import logging

logger = logging.getLogger("assets")


# Create your views here.

@login_required
def index(request):
    allow_user_list = ['admin', 'dengchao', 'wangjialong', 'shiwenjun', 'zhangxinwang', 'liukui', 'lixuesong', 'mabo']
    if request.user.username not in allow_user_list:
        return render(request, "gpublish/403.html", {"username": request.user.username})

    return render(request, "assets/index.html", locals())


@login_required
def alist(request):
    allow_user_list = ['admin', 'dengchao', 'wangjialong', 'shiwenjun', 'zhangxinwang', 'liukui', 'lixuesong', 'mabo']
    if request.user.username not in allow_user_list:
        return render(request, "gpublish/403.html", {"username": request.user.username})

    assets = models.Asset.objects.all()
    return render(request, "assets/alist.html", locals())


@login_required
def dashboard(request):
    return HttpResponse("还没开发")


@login_required
def detail(request, asset_id):
    # 弃用
    asset = get_object_or_404(models.Asset, pk=asset_id)
    return render(request, "assets/detail.html", locals())


@login_required
def asset_detail(request, pri_ip):
    asset = get_object_or_404(models.Asset, private_ip1=pri_ip)
    return render(request, "assets/asset_detail.html", locals())


@login_required
def add_asset(request):
    if request.method == "GET":
        project_set = models.Project.objects.all()
        return render(request, "assets/add_asset.html", locals())

    if request.method == "POST":
        logger.info("提交数据有：")
        logger.info(request.POST)

        asset_type = request.POST.get("asset_type").strip()
        hostname = request.POST.get("hostname").strip()
        sn = request.POST.get("sn").strip()
        status = request.POST.get("status")
        os_type = request.POST.get("os_type").strip()
        idc = request.POST.get("idc")
        public_ip = request.POST.get("public_ip").strip()
        private_ip1 = request.POST.get("private_ip1").strip()
        private_ip2 = request.POST.get("private_ip2").strip()
        private_ip3 = request.POST.get("private_ip3").strip()
        cpu = request.POST.get("cpu").strip()
        memory = request.POST.get("memory").strip()
        disk = request.POST.get("disk").strip()
        project_list = request.POST.getlist("project_name")

        msg_dict = {
            "message": "",
            "hostname": hostname,
            "ip": private_ip1
        }

        # 数据修整
        try:
            if "centos" in os_type.lower():
                os_release = re.search("centos", os_type, re.I).group() + " " + \
                             re.search("\d\S*\d*", os_type).group()
            elif "red hat" in os_type.lower():
                os_release = re.search("red hat", os_type, re.I).group() + " " + \
                             re.search("\d\S*\d*", os_type).group()

            else:
                os_release = os_type
        except Exception as e:
            message = "系统版本%s不符合要求, 原因：%s" % (os_type, e)
            msg_dict['message'] = message
            return JsonResponse(msg_dict)

        obj, created = models.Asset.objects.get_or_create(
            hostname=hostname,
            defaults={
                "asset_type": asset_type,
                "sn": sn,
                "status": int(status),
                "os_type": os_release,
                "public_ip": public_ip,
                "private_ip1": private_ip1,
                "private_ip2": private_ip2,
                "private_ip3": private_ip3,
                "cpu": int(cpu),
                "memory": int(memory),
                "disk": int(disk),
                "idc": models.IDC.objects.get(name=idc)
            }
        )

        if not created:
            msg_dict['message'] = "资产已经存在"
            return JsonResponse(msg_dict)
        else:
            for project in project_list:
                pro_ins = models.Project.objects.get(name=project)
                obj.project_name.add(pro_ins)
            msg_dict['message'] = "资产新增成功"
            return JsonResponse(msg_dict)


@login_required
def edit_asset(request, pri_ip):
    if request.method == "GET":
        asset_edit = get_object_or_404(models.Asset, private_ip1=pri_ip)
        # 所属项目
        project_list = []
        project_for_ip_set = asset_edit.project_name.values_list("name")
        for project in project_for_ip_set:
            project_list.append(project[0])
        projects_str = ",".join(project_list)
        # 所有项目
        project_set = models.Project.objects.all()
        return render(request, "assets/edit_asset.html", locals())
    if request.method == "POST":
        print(request.POST)
        asset_type = request.POST.get("asset_type").strip()
        hostname = request.POST.get("hostname").strip()
        sn = request.POST.get("sn").strip()
        status = request.POST.get("status")
        os_type = request.POST.get("os_type").strip()
        idc = request.POST.get("idc")
        public_ip = request.POST.get("public_ip").strip()
        private_ip1 = request.POST.get("private_ip1").strip()
        private_ip2 = request.POST.get("private_ip2").strip()
        private_ip3 = request.POST.get("private_ip3").strip()
        cpu = request.POST.get("cpu").strip()
        memory = request.POST.get("memory").strip()
        disk = request.POST.get("disk").strip()
        project_list = request.POST.getlist("project_name")

        msg_dict = {
            "message": "",
            "hostname": hostname,
            "ip": private_ip1
        }

        # 数据修整
        try:
            if "centos" in os_type.lower():
                os_release = re.search("centos", os_type, re.I).group() + " " + \
                             re.search("\d\S*\d*", os_type).group()
            elif "red hat" in os_type.lower():
                os_release = re.search("red hat", os_type, re.I).group() + " " + \
                             re.search("\d\S*\d*", os_type).group()

            else:
                os_release = os_type
        except Exception as e:
            message = "系统版本%s不符合要求, 原因：%s" % (os_type, e)
            msg_dict['message'] = message
            return JsonResponse(msg_dict)

        asset_edit = models.Asset.objects.filter(private_ip1=pri_ip)
        idc_ins = models.IDC.objects.get(name=idc)
        asset_edit.update(
            asset_type=asset_type,
            hostname=hostname,
            sn=sn,
            status=int(status),
            os_type=os_release,
            public_ip=public_ip,
            private_ip1=private_ip1,
            private_ip2=private_ip2,
            private_ip3=private_ip3,
            cpu=int(cpu),
            memory=int(memory),
            disk=int(disk),
            idc=idc_ins
        )

        # 移除旧项目
        for pro_ins in asset_edit[0].project_name.all():
            asset_edit[0].project_name.remove(pro_ins)

        # 增加新项目
        for pro in project_list:
            pro_ins = models.Project.objects.get(name=pro)
            asset_edit[0].project_name.add(pro_ins)

        msg_dict['message'] = "资产更新成功"
        return JsonResponse(msg_dict)


@login_required
def delete_asset(request, pri_ip):
    if request.method == "GET":
        asset_del = models.Asset.objects.filter(private_ip1=pri_ip)
        hostname = asset_del[0].hostname
        msg_dict = {
            "message": "",
            "hostname": hostname,
            "ip": pri_ip
        }

        try:
            asset_del.delete()
            message = "资产删除成功"
            msg_dict['message'] = message
            return JsonResponse(msg_dict)
        except Exception as e:
            msg_dict['message'] = str(e)
            return JsonResponse(msg_dict)


def autoadd(request):
    if request.method == "POST":
        data = eval(request.body.decode())

        logger.info("增加资产，POST数据：\n%s" % data)
        hostname = data.get('hostname')

        if hostname:
            public_ip = data.get('public_ip')
            if len(public_ip) >= 1:
                public_ip = public_ip[0]
            else:
                public_ip = None

            private_ip = data.get('private_ip')
            if len(private_ip) == 1:
                idc1, private_ip1 = private_ip[0]
                idc2, private_ip2 = ('其它机房', None)
                idc3, private_ip3 = ('其它机房', None)
                idc_name = idc1
            elif len(private_ip) == 2:
                idc1, private_ip1 = private_ip[0]
                idc2, private_ip2 = private_ip[1]
                idc3, private_ip3 = ('其它机房', None)
                if '机房' in idc1:
                    idc_name = idc1
                elif '机房' in idc2:
                    idc_name = idc2
                    private_ip1, private_ip2 = private_ip2, private_ip1
                else:
                    idc_name = '其它机房'
            elif len(private_ip) >= 3:
                idc1, private_ip1 = private_ip[0]
                idc2, private_ip2 = private_ip[1]
                idc3, private_ip3 = private_ip[2]
                if '机房' in idc1:
                    idc_name = idc1
                elif '机房' in idc2:
                    idc_name = idc2
                    private_ip1, private_ip2 = private_ip2, private_ip1
                elif '机房' in idc3:
                    idc_name = idc3
                    private_ip1, private_ip3 = private_ip3, private_ip1
                else:
                    idc_name = '其它机房'
            else:
                idc1, private_ip1 = ('其它机房', None)
                idc2, private_ip2 = ('其它机房', None)
                idc3, private_ip3 = ('其它机房', None)
                idc_name = '其它机房'
            try:
                idc = models.IDC.objects.get(name=idc_name)
            except:
                idc_name = '其它机房'
                idc = models.IDC.objects.get(name=idc_name)
            try:
                # 更新或增加资产
                obj, created = models.Asset.objects.update_or_create(
                    hostname=hostname,
                    defaults={
                        'sn': data.get('sn'),
                        'asset_type': data.get('asset_type'),
                        'status': 0,
                        'os_type': data.get('os_type'),
                        'public_ip': public_ip,
                        'private_ip1': private_ip1,
                        'private_ip2': private_ip2,
                        'private_ip3': private_ip3,
                        'idc': idc,
                        'cpu': data.get('cpu'),
                        'memory': data.get('memory'),
                        'disk': data.get('disk')
                    }
                )
                if created:
                    return HttpResponse("资产数据已添加！")
                else:
                    return HttpResponse("资产数据已更新！")
            except Exception as e:
                return HttpResponse("资产数据添加出错：%s" % e)
        else:
            return HttpResponse("资产主机名hostname为空，请检查数据！")


import paramiko
from multiprocessing import Pool


def check_connectivity(ip, timeout=5):
    username = 'root'
    auth_file = '/root/.ssh/id_rsa'
    ssh = paramiko.SSHClient()
    ssh.set_missing_host_key_policy(paramiko.AutoAddPolicy)
    try:
        ssh.connect(ip, username=username, key_filename=auth_file, timeout=timeout)
    except Exception as e:
        return {
            "RC": 1,
            "MSG": str(e),
            "IP": ip
        }
    else:
        ssh.close()
        return {
            "RC": 0,
            "MSG": "OK",
            "IP": ip
        }


def assets_exception_report():
    # 统计CMDB无法连接的资产，并发邮件通知

    no_connect_ip_list = []
    all_queries = models.Asset.objects.values_list('private_ip1')
    all_hosts = []
    for item in all_queries:
        all_hosts.append(item[0])
    all_hosts.remove('172.28.161.150')

    pool_apply_async_list = []
    p = Pool(50)
    for host in all_hosts:
        apply_async_result = p.apply_async(check_connectivity, args=(host, ))
        pool_apply_async_list.append(apply_async_result)
    p.close()
    p.join()

    for apply_result in pool_apply_async_list:
        check_result = apply_result.get()
        if check_result['RC'] == 1:
            idc_name = models.Asset.objects.get(private_ip1=check_result['IP']).idc.name
            no_connect_ip_list.append([check_result['IP'], idc_name])

    subject = "资产主机与172.28.161.150/172.28.172.109不通"
    message = json.dumps(no_connect_ip_list)
    from_email = "GiantAutoOps发布系统 <GiantAutoOps@ztgame.com>"
    recipient_list = []
    users_email = User.objects.filter(groups__name="运维").values_list('email')
    for email in users_email:
        recipient_list.append(email[0])
    # recipient_list = ['dengchao@ztgame.com', ]
    html_message = loader.render_to_string("email/assets_exception.html", locals())
    
    if no_connect_ip_list:
        logger.warning("下列资产主机与172.28.161.150/172.28.172.109不通")
        logger.warning(no_connect_ip_list)
        try:
            logger.info("发邮件通知%s" % ','.join(recipient_list))
            sendemail.delay(subject, message, from_email, recipient_list, html_message=html_message)
            logger.info("发邮件通知运维负责人...成功")
        except Exception as e:
            logger.error("发邮件通知运维负责人...失败，原因：%s" % e)
    else:
        logger.info("CMDB资产...OK")
