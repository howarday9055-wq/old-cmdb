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


@login_required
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


def autoadd(request):
    if request.method == "POST":
        asset_data = request.POST.get('asset_data')
        data = json.loads(asset_data)
        if not data:
            return HttpResponse("没有数据！")
        if not issubclass(dict, type(data)):
            return HttpResponse("数据必须为字典格式！")
        sn = data.get('sn', None)

        # print(real_private_ip1, real_private_ip2, real_private_ip3)
        if sn:
            try:
                # 增加数据
                a = models.Asset(
                    sn=sn,
                    asset_type=data.get("asset_type", None),
                    hostname=data.get("hostname", None),
                    status=0,
                    os_type=data.get("os_type", None),
                    private_ip1=data.get("private_ip", None)[0],
                    cpu=data.get("cpu", None),
                    memory=str(data.get("memory", None)) + "G",
                    disk=str(data.get("disk", None)) + "G"
                )
                a.save()
                return HttpResponse("资产数据已添加！")
            except Exception as e:
                return HttpResponse(e)
        else:
            return HttpResponse("没有资产sn序列号，请检查数据！")
