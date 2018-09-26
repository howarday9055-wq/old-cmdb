from django.db import models
from django.contrib.auth.models import User
from assets.models import Asset

# Create your models here.


class ProjectsName(models.Model):
    repository_type_choices = (
        (0, "GIT"),
        (1, "MANUAL"),
        (2, "TAR")
    )

    name = models.CharField(max_length=64, verbose_name="项目名称")
    repository_type = models.SmallIntegerField(choices=repository_type_choices, default=1, verbose_name="仓库类型")
    if_update = models.BooleanField(verbose_name="执行之前是否更新", default=False)
    notes = models.TextField(verbose_name="备注", blank=True, null=True)
    create_dt = models.DateTimeField(verbose_name="创建时间", auto_now_add=True)
    update_dt = models.DateTimeField(verbose_name="最后修改时间", auto_now=True)
    owner = models.ForeignKey(User, verbose_name="创建者", related_name="projects_name", null=True, blank=True, on_delete=models.SET_NULL)

    def __str__(self):
        return "%s--%s" % (self.name, self.repository_type)

    class Meta:
        db_table = "projects_name"
        verbose_name = "项目名称"
        verbose_name_plural = "项目名称"


class PlaybookLabel(models.Model):
    label = models.CharField(max_length=32, verbose_name="标签")

    def __str__(self):
        return self.label

    class Meta:
        db_table = "playbook_label"
        verbose_name = "playbook标签"
        verbose_name_plural = "playbook标签"


class Playbooks(models.Model):
    inventory_source_choices = (
        (0, "From file in project dir"),
        (1, "From database")
    )
    name = models.CharField(max_length=64, verbose_name="模板名称", unique=True)
    project = models.ForeignKey(ProjectsName, verbose_name="项目名称", null=True, on_delete=models.SET_NULL)
    inventory_source = models.SmallIntegerField(choices=inventory_source_choices, default=0, verbose_name="资源来源")
    inventory_place = models.CharField(max_length=64, verbose_name="资源存放")
    playbook = models.CharField(max_length=256, verbose_name="Playbook")
    extra_vars = models.TextField(verbose_name="额外变量", blank=True, null=True)
    label = models.ManyToManyField(PlaybookLabel, verbose_name="标签", blank=True)
    create_dt = models.DateTimeField(verbose_name="创建时间", auto_now_add=True)
    update_dt = models.DateTimeField(verbose_name="最后修改时间", auto_now=True)

    def __str__(self):
        return self.name

    class Meta:
        db_table = "playbooks"
        verbose_name = "playbook"
        verbose_name_plural = "playbooks"


class InventoryGroups(models.Model):
    g_name = models.CharField(max_length=32, verbose_name="资源分组", unique=True)
    host = models.ManyToManyField(Asset, verbose_name="资源主机")
    g_vars = models.TextField(verbose_name="组变量", blank=True, null=True)

    def __str__(self):
        return self.g_name

    class Meta:
        db_table = "inventory_groups"
        verbose_name = "资源分组"
        verbose_name_plural = "资源分组"


class History(models.Model):
    status_choice = (
        (0, 'OK'),
        (1, 'changed'),
        (2, 'UNREACHABLE'),
        (3, 'FAILED')
    )

    executor = models.ForeignKey(User, verbose_name="执行者")
    exe_playbook = models.CharField(max_length=128, verbose_name="执行的playbook")
    status = models.SmallIntegerField(choices=status_choice, verbose_name="执行状态")
    create_dt = models.DateTimeField(verbose_name="记录时间", auto_now_add=True)

    def __str__(self):
        return "执行者: {p}\n执行的playbook: {pb}\n执行状态: {s}\n时间: {t}".format(
            p=self.executor,
            pb=self.exe_playbook,
            s=self.status,
            t=self.create_dt
        )

    class Meta:
        db_table = 'exe_playbook_records'
        verbose_name = '操作记录'
        verbose_name_plural = '操作记录'
