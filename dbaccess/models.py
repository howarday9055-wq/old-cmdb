from django.db import models
from django.contrib.auth.models import User


# Create your models here.

class DBHosts(models.Model):
    ip = models.GenericIPAddressField(verbose_name="内网IP", unique=True)
    idc = models.CharField(max_length=8, verbose_name="机房", blank=True)

    def __str__(self):
        return self.ip

    class Meta:
        db_table = "db_hosts"
        verbose_name = "DB资产库"
        verbose_name_plural = "DB资产库"


class DBSubProjects(models.Model):
    sub_project = models.CharField(max_length=64, verbose_name="子项目名称", unique=True)
    description = models.CharField(max_length=256, verbose_name="子项目简介", blank=True, null=True)
    bin_name = models.CharField(max_length=64, verbose_name="子项目的二进制文件", blank=True, null=True)
    web_base_dir = models.CharField(max_length=256, verbose_name="子项目代码根目录", blank=True, null=True)
    web_hosts = models.ManyToManyField(DBHosts, verbose_name="项目机器IP", blank=True)
    command_list = models.CharField(max_length=256, verbose_name="执行命令列表", blank=True, null=True)
    check_url = models.CharField(max_length=256, verbose_name="服务检测URL", blank=True, null=True)

    def __str__(self):
        return self.sub_project
    
    class Meta:
        db_table = "db_sub_projects"
        verbose_name = "DB子项目库"
        verbose_name_plural = "DB子项目库"


class DBProjects(models.Model):
    project = models.CharField(max_length=64, verbose_name="项目名称", unique=True)
    sub_project = models.ManyToManyField(DBSubProjects, verbose_name="子项目", blank=True)
    git_url = models.URLField(max_length=256, verbose_name="代码仓库地址")
    git_branch = models.CharField(max_length=64, verbose_name="分支名称", default="master")
    description = models.CharField(max_length=256, verbose_name="项目简介", blank=True, null=True)
    operator = models.ManyToManyField(User, related_name='db_operator', verbose_name="运维负责人", blank=True)
    developer = models.ManyToManyField(User, related_name='db_developer', verbose_name="开发负责人", blank=True)


    def __str__(self):
        return self.project

    class Meta:
        db_table = "db_projects"
        verbose_name = "DB项目库"
        verbose_name_plural = "DB项目库"


class ProjectSubmitRecords(models.Model):
    # 大项目版本提交记录
    # 不通项目git version允许相同
    # 同一个项目git version有且只有一条记录
    project = models.CharField(max_length=128, verbose_name="提交的项目", blank=True, null=True)
    git_version = models.CharField(max_length=32, verbose_name="提交的GitCommit", blank=True, null=True)
    date_version = models.CharField(max_length=8, verbose_name="提交的代码日期版本", blank=True, null=True)
    bin_version = models.CharField(max_length=32, verbose_name="提交的二进制版本", blank=True, null=True)
    content = models.TextField(verbose_name="发布的功能", blank=True, null=True)
    submit_time = models.DateTimeField(verbose_name="提交的时间", auto_now_add=True)
    submitter = models.CharField(max_length=64, verbose_name="提交人", blank=True, null=True)

    def __str__(self):
        return "{}提交了项目{}，git commit：{}".format(self.submitter, self.project, self.git_version)

    class Meta:
        db_table = "project_submit_records"
        verbose_name = "DB项目提交记录"
        verbose_name_plural = "DB项目提交记录"


class SubProjectPublishRecords(models.Model):
    # 子项目发布记录
    # 同一个子项目git commit有且只有一条记录
    parent_project = models.CharField(max_length=64, verbose_name="所属父项目", blank=True, null=True)
    sub_project = models.CharField(max_length=256, verbose_name="已发布的子项目", blank=True, null=True)
    web_hosts = models.ManyToManyField(DBHosts, verbose_name="已发布的机器", blank=True)
    git_commit = models.CharField(max_length=32, verbose_name="GitCommit", blank=True, null=True)
    publisher = models.CharField(max_length=64, verbose_name="发布者", blank=True, null=True)
    if_finish = models.BooleanField(verbose_name="子项目下所有机器是否发布完成", default=False)
    finish_time = models.DateTimeField(verbose_name="发布完成的时间", auto_now=True)

    def __str__(self):
        return "{}在{}发布了项目{}，机器有：{}".format(self.publisher, self.finish_time, self.sub_project, self.web_hosts)

    class Meta:
        db_table = "sub_project_publish_records"
        verbose_name = "DB子项目发布记录"
        verbose_name_plural = "DB子项目发布记录"
