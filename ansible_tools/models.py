from django.db import models
from django.contrib.auth.models import User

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
    name = models.CharField(max_length=64, verbose_name="模板名称")
    project = models.ForeignKey(ProjectsName, verbose_name="项目名称", null=True, on_delete=models.SET_NULL)
    inventory_source = models.SmallIntegerField(choices=inventory_source_choices, default=0, verbose_name="资源来源")
    inventory_place = models.CharField(max_length=64, verbose_name="资源存放")
    playbook = models.CharField(max_length=256, verbose_name="Playbook")
    extra_vars = models.TextField(verbose_name="额外变量", blank=True, null=True)
    label = models.ManyToManyField(PlaybookLabel, verbose_name="标签", blank=True)
    create_dt = models.DateTimeField(verbose_name="创建时间", auto_now_add=True)
    update_dt = models.DateTimeField(verbose_name="最后修改时间", auto_now=True)

    def __str__(self):
        return "%s--%s--%s" % (self.name, self.project, self.playbook)

    class Meta:
        db_table = "playbooks"
        verbose_name = "playbook"
        verbose_name_plural = "playbooks"


class InventoryGroups(models.Model):
    pass


class History(models.Model):
    pass
