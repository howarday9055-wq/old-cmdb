import datetime

from django.db import models

from assets.models import IDC
# Create your models here.

class IPInfo(models.Model):
    line_choices = (
        (0, '阿里云'),
        (1, '腾讯云'),
        (2, '金山云'),
        (3, '帝联'),
        (4, '移动'),
        (5, '联通'),
        (6, '电信'),
        (7, '巨人')
    )

    ip = models.GenericIPAddressField(verbose_name="公网IP", unique=True)
    idc = models.ForeignKey(IDC, verbose_name="所属机房", null=True, on_delete=models.SET_NULL)
    line = models.SmallIntegerField(choices=line_choices, verbose_name="所属线路")

    def __str__(self):
        return self.ip

    class Meta:
        verbose_name = "公网IP信息"
        verbose_name_plural = verbose_name


class DomainInfo(models.Model):
    platform_choices = (
        (0, 'DNSPod'),
        (1, 'AliYun')
    )

    domain = models.CharField(max_length=100, verbose_name="域名", unique=True)
    description = models.CharField(max_length=200, verbose_name="域名所属业务")
    platform = models.SmallIntegerField(choices=platform_choices, verbose_name="运营平台", default=1)

    def __str__(self):
        return self.domain

    class Meta:
        verbose_name = "域名信息"
        verbose_name_plural = verbose_name


class RecordInfo(models.Model):

    record_status_choice = (
        (0, 'enable'),
        (1, 'disable')
    )

    ip_data = models.ForeignKey(IPInfo, verbose_name="IP信息")
    sub_domain = models.CharField(max_length=100, verbose_name="子域名")
    domain = models.CharField(max_length=100, verbose_name="域名")
    domain_data = models.ForeignKey(DomainInfo, verbose_name="域名信息")
    record_id = models.CharField(max_length=30, verbose_name="记录ID", blank=True)
    record_status = models.SmallIntegerField(choices=record_status_choice, verbose_name="记录状态", default=0)

    def __str__(self):
        return "{} {}".format(self.ip_data, self.record_id)

    class Meta:
        verbose_name = "域名记录"
        verbose_name_plural = verbose_name


class SwitchLog(models.Model):

    status_choices = (
        (0, 'enable'),
        (1, 'disable')
    )

    record = models.CharField(max_length=500, verbose_name="操作记录", blank=True)
    user = models.CharField(max_length=20, verbose_name="操作人")
    status = models.SmallIntegerField(choices=status_choices, verbose_name="状态")
    add_time = models.DateTimeField(verbose_name="添加时间", default=datetime.datetime.now)

    def __str__(self):
        return self.user

    class Meta:
        verbose_name = "切换日志"
        verbose_name_plural = verbose_name



