from django.db import models
from assets.models import IDC, Asset
# Create your models here.


class Passport(models.Model):
    pid = models.IntegerField(verbose_name="账号ID", unique=True)
    port = models.IntegerField(verbose_name="端口")
    user = models.CharField(max_length=20, verbose_name="用户")
    password = models.CharField(max_length=100, verbose_name="密码")
    name = models.CharField(max_length=20, verbose_name="所属")
    description = models.TextField(verbose_name="描述")

    def __str__(self):
        return self.description

    class Meta:
        verbose_name = "账号信息"
        verbose_name_plural = verbose_name


class SwitchDB(models.Model):

    name = models.CharField(max_length=20, verbose_name="数据库所属业务")
    description = models.TextField(verbose_name="描述", blank=True, null=True)

    idc1_hosts = models.CharField(max_length=300, verbose_name="机房-1-机器")
    idc2_hosts = models.CharField(max_length=300, verbose_name="机房-2-机器")
    idc3_hosts = models.CharField(max_length=300, verbose_name="机房-3-机器", blank=True)
    idc1 = models.ForeignKey(IDC, verbose_name="机房-1", related_name="idc1", null=True, on_delete=models.SET_NULL)
    idc2 = models.ForeignKey(IDC, verbose_name="机房-2", related_name="idc2", null=True, on_delete=models.SET_NULL)
    idc3 = models.ForeignKey(IDC, verbose_name="机房-3", related_name="idc3", null=True, blank=True, on_delete=models.SET_NULL)
    current_idc = models.ForeignKey(IDC, verbose_name="当前主库机房", related_name="current_idc", null=True, on_delete=models.SET_NULL)
    minor_idc = models.ForeignKey(IDC, verbose_name="第一从库机房", related_name="minor_idc", null=True, on_delete=models.SET_NULL)
    slave_idc = models.ForeignKey(IDC, verbose_name="第二从库机房", related_name="slave_idc", null=True, blank=True, on_delete=models.SET_NULL)
    business_hosts = models.ManyToManyField(Asset, verbose_name="业务机器", blank=True)
    passport = models.ForeignKey(Passport, verbose_name="账号信息", null=True, on_delete=models.SET_NULL)

    def __str__(self):
        return self.name

    class Meta:
        verbose_name = "主库机房切换"
        verbose_name_plural = verbose_name