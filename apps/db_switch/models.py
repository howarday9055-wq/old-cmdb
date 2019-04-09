from django.db import models
from assets.models import IDC, Asset
# Create your models here.


class SwitchDB(models.Model):

    name = models.CharField(max_length=20, verbose_name="数据库所属业务")
    description = models.TextField(verbose_name="描述", blank=True, null=True)

    idc1_hosts = models.CharField(max_length=300, verbose_name="机房-1-机器")
    idc2_hosts = models.CharField(max_length=300, verbose_name="机房-2-机器")
    idc1 = models.ForeignKey(IDC, verbose_name="机房-1", related_name="idc1", null=True, on_delete=models.SET_NULL)
    idc2 = models.ForeignKey(IDC, verbose_name="机房-2", related_name="idc2", null=True, on_delete=models.SET_NULL)
    current_idc = models.ForeignKey(IDC, verbose_name="当前主库机房", related_name="current_idc", null=True, on_delete=models.SET_NULL)
    business_hosts = models.ManyToManyField(Asset, verbose_name="业务机器", blank=True)

    def __str__(self):
        return self.name

    class Meta:
        verbose_name = "主库机房切换"
        verbose_name_plural = verbose_name