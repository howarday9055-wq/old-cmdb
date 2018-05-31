# -*- coding: utf-8 -*-
from __future__ import unicode_literals

from django.shortcuts import render
from django.http import HttpResponse
from django.http import HttpResponseRedirect
from django.views.decorators.csrf import csrf_exempt
import json
from assets import models
# from assets import asset_handler
from django.shortcuts import get_object_or_404
from django.contrib.auth.decorators import login_required

from tools.change_ip import get_section_ip, shujubu_ip, mobile_project

# Create your views here.

@login_required
def index(request):
    return render(request, "assets/index.html", locals())

@login_required
def alist(request):
    assets = models.Asset.objects.all()
    return render(request, "assets/alist.html", locals())

@login_required
def dashboard(request):
    pass

@login_required
def detail(request, asset_id):
    asset = get_object_or_404(models.Asset, pk=asset_id)
    return render(request, "assets/detail.html", locals())

@login_required
def add(request):
    if request.method == "GET":
        return render(request, "assets/addassets.html")

    if request.method == "POST":

        a = models.Asset(
            asset_type=request.POST.get("asset_type", ""),
            hostname=request.POST.get("hostname", ""),
            sn=request.POST.get("sn", ""),
            status=request.POST.get("status", ""),
            os_type=request.POST.get("os_type", ""),
            public_ip=request.POST.get("public_ip", ""),
            private_ip1=request.POST.get("private_ip1", ""),
            private_ip2=request.POST.get("private_ip2", ""),
            private_ip3=request.POST.get("private_ip3", ""),
            cpu=request.POST.get("cpu", ""),
            memory=request.POST.get("memory", ""),
            disk=request.POST.get("disk", ""),
            memo=request.POST.get("memo", "")
        )
        a.save()
        asset_obj = models.Asset.objects.get(sn=request.POST.get("sn"))
        models.IDC.objects.get_or_create(name=request.POST.get("idc"))
        idc_name = models.IDC.objects.get(name=request.POST.get("idc"))
        asset_obj.idc = idc_name
        asset_obj.save()
        models.Service.objects.get_or_create(name=request.POST.get("service_tags"))
        service_name = models.Service.objects.get(name=request.POST.get("service_tags"))
        asset_obj.service_tags.add(service_name)
        return HttpResponseRedirect("/assets/alist")


def edit(request, row_id):
    if request.method == "POST":
        asset_obj = models.Asset.objects.get(id=request.POST.get("id", ""))
        if asset_obj:
            asset_obj.update(
                asset_type=request.POST.get("asset_type", ""),
                hostname=request.POST.get("hostname", ""),
                sn=request.POST.get("sn", ""),
                status=request.POST.get("status", ""),
                os_type=request.POST.get("os_type", ""),
                public_ip=request.POST.get("public_ip", ""),
                private_ip1=request.POST.get("private_ip1", ""),
                private_ip2=request.POST.get("private_ip2", ""),
                private_ip3=request.POST.get("private_ip3", ""),
                cpu=request.POST.get("cpu", ""),
                memory=request.POST.get("memory", ""),
                disk=request.POST.get("disk", ""),
                memo=request.POST.get("memo", "")
            )
            models.IDC.objects.get_or_create(name=request.POST.get("idc"))
            idc_name = models.IDC.objects.get(name=request.POST.get("idc"))
            asset_obj.idc = idc_name
            asset_obj.save()
            models.Service.objects.get_or_create(name=request.POST.get("service_tags"))
            service_name = models.Service.objects.get(name=request.POST.get("service_tags"))
            asset_obj.service_tags.add(service_name)
            return HttpResponse("资产数据已更新！")


def delete(request):
    if request.method == "POST":
        asset_obj = models.Asset.objects.get(id=request.POST.get("id", ""))
        if asset_obj:
            asset_obj.delete()
            return HttpResponse("资产数据已删除！")


def report(request):
    ip_room = {
        "yangpu": ["10.20.48", "10.20.49", "10.20.50"],
        "beijing": ["10.20.8", "10.20.9", "172.28.1"],
        "jiading": ["172.28.161", "172.28.171", "172.28.174"],
        "zhenru": ["172.29.203", "172.29.100", "172.29.101", "172.29.105", "172.29.106"],
        "guoan": ["172.30.100", "172.30.101", "172.30.102", "172.30.104"],
        "songjiang": ["192.168.101", "192.168.150", "10.10.100", "10.10.102"]
    }

    change_pingyin_to_hanzi = {
        "yangpu": "杨浦机房",
        "beijing": "北京机房",
        "jiading": "嘉定机房",
        "zhenru": "真如机房",
        "guoan": "国安机房",
        "songjiang": "松江机房"
    }

    if request.method == "POST":
        asset_data = request.POST.get('asset_data')
        data = json.loads(asset_data)
        if not data:
            return HttpResponse("没有数据！")
        if not issubclass(dict, type(data)):
            return HttpResponse("数据必须为字典格式！")
        sn = data.get('sn', None)
        # 获取IP地址
        raw_public_ip = data.get("public_ip", None)
        if raw_public_ip:
            real_public_ip = raw_public_ip[0]
        else:
            real_public_ip = None

        raw_private_ip = data.get("private_ip", None)
        ip_list = []
        real_private_ip1 = ""
        real_private_ip2 = ""
        real_private_ip3 = ""
        for ip in raw_private_ip:
            res_ip = get_section_ip(ip, 3)
            for k, v in ip_room.items():
                if res_ip in v:
                    real_private_ip1 = ip
                    idc = change_pingyin_to_hanzi[k]
            if ip not in shujubu_ip:
                ip_list.append(ip)
        print(ip_list)
        ip_list.remove(real_private_ip1)
        if "192.168.122.1" in ip_list:
            ip_list.remove("192.168.122.1")

        if real_private_ip1 in mobile_project["passport-api"]:
            project_name_list = ["passport-api", "passport-api.sdk", "passport2", "passport3", "payment3"]
        elif real_private_ip1 in mobile_project["stat"]:
            project_name_list = ["stat", "plugin", "push-on-bar.plugin"],
        elif real_private_ip1 in mobile_project["data-collect"]:
            project_name_list = ["data-collect"]
        elif real_private_ip1 in mobile_project["queue"]:
            project_name_list = ["queue"]
        elif real_private_ip1 in mobile_project["data-analysis2.0"]:
            project_name_list = ["data-analysis2.0"]
        elif real_private_ip1 in mobile_project["promoter"]:
            project_name_list = ["promoter"]
        elif real_private_ip1 in mobile_project["ga"]:
            project_name_list = ["ga"]
        elif real_private_ip1 in mobile_project["docs"]:
            project_name_list = ["docs"]
        elif real_private_ip1 in mobile_project["risk2.0"]:
            project_name_list = ["risk2.0"]
        elif real_private_ip1 in mobile_project["risk-control"]:
            project_name_list = ["risk-control"]
        elif real_private_ip1 in mobile_project["kafka-consumer"]:
            project_name_list = ["kafka-consumer"]

        if len(ip_list) == 2:
            real_private_ip2 = ip_list[0]
            real_private_ip3 = ip_list[1]
        elif len(ip_list) == 1:
            real_private_ip2 = ip_list[0]
            real_private_ip3 = None
        elif len(ip_list) == 0:
            real_private_ip2 = None
            real_private_ip3 = None

        #print(real_private_ip1, real_private_ip2, real_private_ip3)
        if sn:
            try:
                # 增加数据
                a = models.Asset(
                    sn=sn,
                    asset_type="pm",
                    hostname=data.get("hostname", None),
                    status=0,
                    os_type=data.get("os_type", None),
                    public_ip=real_public_ip,
                    private_ip1=real_private_ip1,
                    private_ip2=real_private_ip2,
                    private_ip3=real_private_ip3,
                    cpu=data.get("cpu", None),
                    memory=str(data.get("memory", None)) + "G",
                    disk=str(data.get("disk", None)) + "G"
                )
                a.save()
                asset_obj = models.Asset.objects.get(sn=sn)
                # 添加机房信息
                idc_name = models.IDC.objects.get(name=idc)
                asset_obj.idc = idc_name
                asset_obj.save()
                # 添加项目信息
                for project in project_name_list:
                    models.Project.objects.get_or_create(name=project)
                    project_name = models.Project.objects.get(name=project)
                    asset_obj.project_name.add(project_name)

                return HttpResponse("资产数据已添加！")
            except Exception as e:
                return HttpResponse(e)
        else:
            return HttpResponse("没有资产sn序列号，请检查数据！")
