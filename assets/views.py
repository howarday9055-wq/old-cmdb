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

        asset_type = request.POST.get("asset_type", "")
        hostname = request.POST.get("hostname", "")
        sn = request.POST.get("sn", "")
        status = request.POST.get("status", "")
        os_type = request.POST.get("os_type", "")
        idc = request.POST.get("idc", "")
        public_ip = request.POST.get("public_ip", "")
        private_ip1 = request.POST.get("private_ip1", "")
        private_ip2 = request.POST.get("private_ip2", "")
        private_ip3 = request.POST.get("private_ip3", "")
        cpu = request.POST.get("cpu", "")
        memory = request.POST.get("memory", "")
        disk = request.POST.get("disk", "")
        project_list = request.POST.getlist("project_name")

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
            logger.error("主机名修改指定格式出错, 原因：%s" % e)

        asset_set = models.Asset.objects.filter(private_ip1=private_ip1)
        asset_set_1 = models.Asset.objects.filter(sn=sn)
        if asset_set or asset_set_1:
            message = "要新增的资产(序列号: %s\t或者管理IP: %s)已经存在" % (sn, private_ip1)
            logger.warning(message)
            return JsonResponse({"message": message, "sn": sn, "ip": private_ip1})
        else:
            try:
                asset_create = models.Asset(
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
                    disk=int(disk)
                )
                idc_ins = models.IDC.objects.get(name=idc)
                asset_create.idc = idc_ins
                asset_create.save()
                for pro in project_list:
                    pro_ins = models.Project.objects.get(name=pro)
                    asset_create.project_name.add(pro_ins)

                message = "新增资产(序列号: %s\t管理IP: %s)成功" % (sn, private_ip1)
                logger.info(message)
                return JsonResponse({"message": message, "sn": sn, "ip": private_ip1})
            except Exception as e:
                message = "新增资产(序列号: %s\t管理IP: %s)失败，原因：%s" % (sn, private_ip1, e)
                logger.error(message)
                return JsonResponse({"message": message, "sn": sn, "ip": private_ip1}, status=500)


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
        asset_type = request.POST.get("asset_type", "")
        hostname = request.POST.get("hostname", "")
        sn = request.POST.get("sn", "")
        status = request.POST.get("status", "")
        os_type = request.POST.get("os_type", "")
        idc = request.POST.get("idc", "")
        public_ip = request.POST.get("public_ip", "")
        private_ip1 = request.POST.get("private_ip1", "")
        private_ip2 = request.POST.get("private_ip2", "")
        private_ip3 = request.POST.get("private_ip3", "")
        cpu = request.POST.get("cpu", "")
        memory = request.POST.get("memory", "")
        disk = request.POST.get("disk", "")
        project_list = request.POST.getlist("project_name")

        print(idc)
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
            logger.error("主机名修改指定格式出错, 原因：%s" % e)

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
        message = "更新资产(序列号: %s\t管理IP: %s)成功" % (sn, private_ip1)
        logger.info(message)
        return JsonResponse({"message": message, "sn": sn, "ip": private_ip1})


@login_required
def delete_asset(request, pri_ip):
    if request.method == "GET":
        print(pri_ip)
        asset_del = models.Asset.objects.filter(private_ip1=pri_ip)
        sn = asset_del[0].sn
        asset_del.delete()
        message = "资产(%s-%s)删除成功" % (sn, pri_ip)
        logger.info(message)
        return JsonResponse({"message": message, "sn": sn, "ip": pri_ip})


def autoadd(request):
    if request.method == "POST":
        data = eval(request.body.decode())

        logger.info("增加资产，POST数据：\n%s" % data)
        hostname = data.get('hostname', None)

        if hostname:
            public_ip = data.get('public_ip')
            if len(public_ip) >= 1:
                public_ip = public_ip[0]
            else:
                public_ip = None

            private_ip = data.get('private_ip')
            if len(private_ip) == 1:
                idc1, private_ip1 = private_ip[0]
                idc2, private_ip2 = ('其它机房', '0.0.0.0')
                idc3, private_ip3 = ('其它机房', '0.0.0.0')
            elif len(private_ip) == 2:
                idc1, private_ip1 = private_ip[0]
                idc2, private_ip2 = private_ip[1]
                idc3, private_ip3 = ('其它机房', '0.0.0.0')
            elif len(private_ip) >= 3:
                idc1, private_ip1 = private_ip[0]
                idc2, private_ip2 = private_ip[1]
                idc3, private_ip3 = private_ip[2]
            else:
                idc1, private_ip1 = ('其它机房', '0.0.0.0')
                idc2, private_ip2 = ('其它机房', '0.0.0.0')
                idc3, private_ip3 = ('其它机房', '0.0.0.0')
            try:
                idc = models.IDC.objects.get(name=idc1)
            except:
                idc1 = '其它机房'
                idc = models.IDC.objects.get(name=idc1)
            try:
                # 更新或增加资产
                obj, created = models.Asset.objects.update_or_create(
                    hostname=hostname,
                    defaults={
                        'sn': data.get('sn', None),
                        'asset_type': data.get('asset_type', None),
                        'status': 0,
                        'os_type': data.get('os_type', None),
                        'public_ip': public_ip,
                        'private_ip1': private_ip1,
                        'private_ip2': private_ip2,
                        'private_ip3': private_ip3,
                        'idc': idc,
                        'cpu': data.get('cpu', None),
                        'memory': data.get('memory', None),
                        'disk': data.get('disk', None)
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


def assets_exception_report(request):

    import paramiko
    import socket

    def check_connectivity(ip, timeout=5):
        username = 'root'
        auth_file = '/root/.ssh/id_rsa'
        ssh = paramiko.SSHClient()
        ssh.set_missing_host_key_policy(paramiko.AutoAddPolicy)
        try:
            ssh.connect(ip, username=username, key_filename=auth_file, timeout=timeout)
        except socket.timeout as e:
            return (1, str(e))
        else:
            ssh.close()
            return (0, 'OK')

    no_connect_ip_list = []
    all_queries = models.Asset.objects.all()
    for item in all_queries:
        if check_connectivity(item.private_ip1)[0] == 1:
            no_connect_ip_list.append((item.private_ip1, item.idc.name))

    subject = "资产主机与172.28.161.150/172.28.172.109不通"
    message = "\n".join(except_assets_ip)
    from_email = "GiantAutoOps发布系统 <GiantAutoOps@ztgame.com>"
    recipient_list = []
    users_email = User.objects.filter(groups__name="运维").values_list('email')
    for email in users_email:
        recipient_list.append(email[0])
    html_message = loader.render_to_string("email/assets_exception.html", locals())

    try:
        logger.info("发邮件通知%s" % ','.join(recipient_list))
        logger.info(message)
        sendemail.delay(subject, message, from_email, recipient_list, html_message=html_message)
        logger.info("发邮件通知运维负责人...成功")
    except Exception as e:
        logger.error("发邮件通知运维负责人...失败，原因：%s" % e)

    return HttpResponse("OK")
