# -*- coding: utf-8 -*-
from __future__ import unicode_literals

from django.db import models
from django.contrib.auth.models import User
import django.utils.timezone as timezone

# Create your models here.


class Asset(models.Model):
    """所有资产的数据表"""

    asset_type_choice = (
        ("pm", "物理服务器"),
        ("vm", "虚拟服务器"),
    )

    asset_status_choice = (
        (0, "在线"),
        (1, "下线"),
        (2, "未知"),
        (3, "故障"),
        (4, "备用"),
    )

    asset_type = models.CharField(choices=asset_type_choice, max_length=64, default="pm", verbose_name="资产类型")
    hostname = models.CharField(max_length=64, unique=True, verbose_name="主机名")     # 唯一性
    sn = models.CharField(max_length=128, verbose_name="资产序列号", blank=True, null=True)
    status = models.SmallIntegerField(choices=asset_status_choice, default=0, verbose_name="设备状态")
    os_type = models.CharField(max_length=64, verbose_name="操作系统")
    idc = models.ForeignKey('IDC', verbose_name="所在机房", null=True, blank=True, on_delete=models.SET_NULL)

    # public_ip = models.GenericIPAddressField(verbose_name="公网IP", null=True, blank=True)
    public_ip = models.CharField(max_length=64, verbose_name="公网IP", null=True, blank=True)
    private_ip1 = models.GenericIPAddressField(verbose_name="内网IP", null=True, blank=True)
    private_ip2 = models.GenericIPAddressField(verbose_name="内网IP_2", null=True, blank=True)
    private_ip3 = models.GenericIPAddressField(verbose_name="内网IP_3", null=True, blank=True)

    cpu = models.IntegerField(verbose_name='CPU', null=True, blank=True)
    memory = models.IntegerField(verbose_name='内存', null=True, blank=True)
    disk = models.IntegerField(verbose_name="硬盘", null=True, blank=True)
    service_tags = models.ManyToManyField('Service', blank=True, verbose_name="服务标签")
    project_name = models.ManyToManyField('Project', blank=True, verbose_name="所属项目", default=None)
    memo = models.TextField(verbose_name="备注", null=True, blank=True)
    owner = models.ForeignKey(User, related_name="assets", null=True, blank=True, on_delete=models.SET_NULL)

    def __str__(self):
        return self.private_ip1

    class Meta:
        db_table = "assets_asset"
        verbose_name = "资产库"
        verbose_name_plural = "资产库"
        
        
class IDC(models.Model):
    """机房"""
    name = models.CharField(max_length=64, unique=True, verbose_name="机房名称")
    memo = models.CharField(max_length=128, null=True, blank=True, verbose_name="备注")

    def __str__(self):
        return self.name

    class Meta:
        db_table = "assets_idc"
        verbose_name = "机房"
        verbose_name_plural = "机房"


class Service(models.Model):
    """服务标签"""

    name = models.CharField(max_length=128, unique=True, verbose_name="服务标签名")

    def __str__(self):
        return self.name

    class Meta:
        db_table = "assets_service"
        verbose_name = "服务"
        verbose_name_plural = "服务"


class Project(models.Model):
    """项目名称"""

    name = models.CharField(max_length=128, verbose_name="代码目录名称", unique=True)
    alias_name = models.CharField(max_length=128, verbose_name="项目显示名称", blank=True, null=True)
    git_url = models.URLField(max_length=256, verbose_name="代码仓库地址", blank=True)
    git_branch = models.CharField(max_length=64, verbose_name="分支名称", default="master")
    web_path = models.CharField(max_length=256, verbose_name="代码本地地址", blank=True)
    domain_name = models.CharField(max_length=128, verbose_name="域名", blank=True, null=True)
    domain_type = models.CharField(max_length=32, verbose_name="运营商", blank=True, null=True)
    cn_name = models.CharField(max_length=256, verbose_name="项目简介", blank=True, null=True)
    # port = models.IntegerField(verbose_name="端口", blank=True, null=True)
    port = models.CharField(max_length=128, verbose_name="使用端口", blank=True, null=True)
    section_ip = models.CharField(max_length=256, verbose_name="灰度机器", blank=True, null=True)
    test_ip = models.CharField(max_length=256, verbose_name="测试机器", blank=True, null=True)
    comment = models.CharField(max_length=512, verbose_name="运维", blank=True, null=True)
    operator = models.ManyToManyField(User, related_name="operators", verbose_name="运维负责人", blank=True)
    developer = models.ManyToManyField(User, related_name="developers", verbose_name="开发负责人", blank=True)
    start_stop = models.CharField(max_length=256, verbose_name="服务重启命令", blank=True, null=True)

    def __str__(self):
        return self.name

    class Meta:
        db_table = "assets_project"
        verbose_name = "项目库"
        verbose_name_plural = "项目库"
