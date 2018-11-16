from django.db import models
from assets.models import IDC
from django.contrib.auth.models import User
# Create your models here.


class GameId(models.Model):
    game_id = models.PositiveIntegerField(verbose_name="游戏ID", unique=True)
    game_name = models.CharField(verbose_name="游戏名称", max_length=256)
    comments = models.CharField(verbose_name="备注", max_length=256, blank=True, null=True)

    def __str__(self):
        return "%s--%s" % (self.id, self.game_name)

    class Meta:
        db_table = "opstools_gameid"
        verbose_name = "游戏ID表"
        verbose_name_plural = "游戏ID表"


class AliDNSPod(models.Model):
    idc_choices = (
        ("bj", "北京机房"),
        ("jd", "嘉定机房"),
        ("yp", "杨浦机房"),
        ("ga", "国安机房"),
        ("zr", "真如机房"),
        ("sj", "松江机房")
    )
    line_choices = (
        ("other", "未选"),
        ("default", "默认"),
        ("telecom", "电信"),
        ("unicom", "联通"),
        ("mobile", "移动"),
        ("oversea", "海外"),
        ("edu", "教育网")
    )

    rr_name = models.CharField(max_length=64, verbose_name="记录名称")
    record_id = models.CharField(max_length=32, verbose_name="记录ID")
    idc = models.CharField(choices=idc_choices, max_length=32, verbose_name="机房", blank=True, null=True)
    line = models.CharField(choices=line_choices, max_length=64, verbose_name="线路", default="other")
    record_type = models.CharField(max_length=32, verbose_name="记录类型", default="A")
    co = models.CharField(max_length=64, verbose_name="运营商", blank=True, null=True)
    status = models.CharField(max_length=8, verbose_name="解析状态")
    ttl = models.IntegerField(verbose_name="生效时间", default=10)
    value = models.GenericIPAddressField(verbose_name="记录值", blank=True, null=True)
    platform = models.CharField(max_length=8, verbose_name="域名解析平台", default="aliyun")
    update_dt = models.DateTimeField(verbose_name="更新时间", auto_now=True)

    def __str__(self):
        return "%s-%s-%s-%s-%s" % (self.rr_name, self.value ,self.idc, self.line, self.co)

    class Meta:
        db_table = "ali_dns_pod"
        verbose_name = "AliDNSPod"
        verbose_name_plural = "AliDNSPod"


class OperatorLog(models.Model):
    rr_name = models.CharField(max_length=64, verbose_name="记录名称")
    value = models.GenericIPAddressField(verbose_name="记录值", blank=True, null=True)
    line = models.CharField(max_length=64, verbose_name="记录线路", blank=True, null=True)
    idc = models.CharField(max_length=64, verbose_name="记录机房", blank=True, null=True)
    co = models.CharField(max_length=64, verbose_name="记录运营商", blank=True, null=True)
    log_content = models.TextField(verbose_name="操作了什么")
    created_dt = models.DateTimeField(verbose_name="操作时间", auto_now_add=True)
    operator = models.ForeignKey(User, verbose_name="操作者")

    def __str__(self):
        return self.log_content

    class Meta:
        db_table = "operator_log"
        verbose_name = "DNS记录操作日志"
        verbose_name_plural = "DNS记录操作日志"


class DomainSslInfo(models.Model):
    domain_name = models.CharField(max_length=128, verbose_name="域名", unique=True)
    expire_time = models.DateTimeField(verbose_name="证书到期时间", blank=True, null=True)
    expire_days = models.IntegerField(verbose_name="证书剩余天数", blank=True, null=True)
    principal = models.CharField(max_length=64, verbose_name="域名所属人", blank=True, null=True)
    if_alarm = models.BooleanField(verbose_name="报警开关", default=True)
    remarks = models.CharField(max_length=256, verbose_name="备注信息", blank=True, null=True)

    def __str__(self):
        return "{}剩余天数{}".format(self.domain_name, self.expire_days)

    class Meta:
        db_table = "domain_ssl_info"
        verbose_name = "域名证书过期"
        verbose_name_plural = "域名证书过期"


class ContactInfo(models.Model):
    username = models.CharField(max_length=128, verbose_name="姓名", unique=True)
    email = models.EmailField(blank=True, null=True, verbose_name="邮件")
    telephone = models.CharField(max_length=11, verbose_name="手机", blank=True, null=True)

    def __str__(self):
        return self.username

    class Meta:
        db_table = "contact_info"
        verbose_name = "联系人信息"
        verbose_name_plural = "联系人信息"








