from django.db import models

from assets.models import IDC
# Create your models here.

class BusinessInfo(models.Model):
    script_type_choices = (
        ('python2', 'Python2'),
        ('python3', 'Python3'),
        ('sh', 'Shell'),
        ('java', 'Java')
    )

    business = models.CharField(max_length=20, verbose_name="数据库所属业务", unique=True)
    description = models.TextField(verbose_name="描述", blank=True, null=True)
    current_idc = models.ForeignKey(IDC, verbose_name="当前主库机房", null=True, on_delete=models.SET_NULL)
    all_idc = models.ManyToManyField(IDC, verbose_name="所有机房", blank=True, related_name="ALLIDC")
    exec_script = models.FileField(upload_to="script/%Y/%m", max_length=100, verbose_name="执行脚本", blank=True)
    script_type = models.CharField(choices=script_type_choices, verbose_name="主从切换脚本类型", max_length=30, default='python3')
    script_dir = models.CharField(max_length=500, verbose_name="主从切换脚本目录", default='')
    script_name = models.CharField(max_length=300, verbose_name="主从切换脚本名称", default='')
    mal_script_type = models.CharField(choices=script_type_choices, verbose_name="故障切换脚本类型", max_length=30, default="python3")
    mal_script_dir = models.CharField(max_length=500, verbose_name="故障切换脚本目录", default='')
    mal_script_name = models.CharField(max_length=300, verbose_name="故障切换脚本名称", default='')

    def __str__(self):
        return self.business

    class Meta:
        verbose_name = "数据库业务信息"
        verbose_name_plural = verbose_name


class OperationLog(models.Model):
    business = models.CharField(max_length=20, verbose_name="数据库所属业务")
    switch_to_idc = models.CharField(max_length=30, verbose_name="切换至机房")
    operator = models.CharField(max_length=20, verbose_name="操作者")
    status = models.BooleanField(verbose_name="切换结果", default=True)

    def __str__(self):
        return "%s %s %s" % (self.operator, self.business, self.switch_to_idc)

    class Meta:
        verbose_name = "数据库切换操作日志"
        verbose_name_plural = verbose_name