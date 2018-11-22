from django.db import models
from django.contrib.auth.models import User


# Create your models here.

class DBAccessHosts(models.Model):
    ip = models.GenericIPAddressField(verbose_name="内网IP", unique=True)
    idc = models.CharField(max_length=8, verbose_name="机房", blank=True)

    def __str__(self):
        return self.ip

    class Meta:
        db_table = "dbaccess_hosts"
        verbose_name = "DBAccess资产库"
        verbose_name_plural = "DBAccess资产库"


class DBAccessProjects(models.Model):
    project = models.CharField(max_length=64, verbose_name="项目名称", unique=True)
    bin_name = models.CharField(max_length=64, verbose_name="二进制文件名称", blank=True)
    web_path = models.CharField(max_length=256, verbose_name="代码目录")
    git_url = models.URLField(max_length=256, verbose_name="代码仓库地址")
    git_branch = models.CharField(max_length=64, verbose_name="分支名称", default="master")
    description = models.CharField(max_length=256, verbose_name="项目简介", blank=True, null=True)
    web_list = models.CharField(max_length=256, verbose_name="发布机器列表")
    web_hosts = models.ManyToManyField(DBAccessHosts, verbose_name="发布机器")
    operator = models.ManyToManyField(User, related_name='db_operator', verbose_name="运维负责人", blank=True)
    developer = models.ManyToManyField(User, related_name='db_developer', verbose_name="开发负责人", blank=True)

    def __str__(self):
        return self.project

    class Meta:
        db_table = "dbaccess_projects"
        verbose_name = "DBAccess项目库"
        verbose_name_plural = "DBAccess项目库"


class PublishRecords(models.Model):
    pproject = models.CharField(max_length=128, verbose_name="发布项目", blank=True)
    git_version = models.CharField(max_length=32, verbose_name="GitCommit", blank=True)
    web_version = models.CharField(max_length=8, verbose_name="代码版本号", blank=True)
    bin_version = models.CharField(max_length=32, verbose_name="二进制版本", blank=True)
    pcontent = models.TextField(verbose_name="发布功能", blank=True, null=True)
    submit_time = models.DateTimeField(verbose_name="提交时间", auto_now_add=True)
    if_test = models.BooleanField(verbose_name="是否测试", default=False)
    if_online = models.BooleanField(verbose_name="是否发布", default=False)
    plogs = models.TextField(verbose_name="发布日志", blank=True, null=True)
    submitter = models.CharField(max_length=64, verbose_name="提交人", blank=True, null=True)
    publisher = models.CharField(max_length=64, verbose_name="发布人", blank=True, null=True)
    finish_time = models.DateTimeField(verbose_name="结束时间", auto_now=True)

    def __str__(self):
        return "%s在%s提交了%s" % (self.submitter, self.submit_time, self.pproject)

    class Meta:
        db_table = "dbacess_publish_records"
        verbose_name = "DBAccess发布记录"
        verbose_name_plural = "DBAccess发布记录"
