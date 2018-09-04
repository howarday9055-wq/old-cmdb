from django.db import models

# Create your models here.


class MarkRelease(models.Model):
    m_project = models.CharField(max_length=128, verbose_name="发布项目", blank=True)
    m_version = models.CharField(max_length=64, verbose_name="发布版本", unique=True)
    m_notes = models.TextField(verbose_name="发布功能", blank=True, null=True)
    m_time = models.DateTimeField(verbose_name="提交时间", auto_now_add=True)
    if_test = models.BooleanField(verbose_name="是否测试", default=False)
    if_section = models.BooleanField(verbose_name="是否灰度", default=False)
    if_online = models.BooleanField(verbose_name="是否发布", default=False)
    git_url = models.URLField(max_length=256, verbose_name="代码仓库地址", blank=True)
    web_path = models.CharField(max_length=256, verbose_name="代码本地地址", blank=True)
    logs = models.TextField(verbose_name="发布日志", blank=True, null=True)
    author = models.CharField(max_length=64, verbose_name="提交人", blank=True, null=True)
    sec_publisher = models.CharField(max_length=64, verbose_name="灰度发布人", blank=True, null=True)
    full_publisher = models.CharField(max_length=64, verbose_name="全量发布人", blank=True, null=True)
    finish_time = models.DateTimeField(verbose_name="结束时间", auto_now=True)

    def __str__(self):
        return "%s--%s--%s" % (self.m_project, self.m_version, self.m_time)

    class Meta:
        db_table = "release_markrelease"
        verbose_name = "线上发布提交记录"
        verbose_name_plural = "线上发布提交记录"


class TestRelease(models.Model):
    test_version = models.OneToOneField(
        MarkRelease,
        on_delete=models.CASCADE,
        primary_key=True,
        verbose_name="测试版本"
    )
    test_name = models.CharField(max_length=64, verbose_name="测试人员", blank=True)
    test_time = models.DateTimeField(verbose_name="测试时间", auto_now_add=True)
    test_comment = models.TextField(verbose_name="测试批注", blank=True, null=True)

    def __str__(self):
        return "%s\n%s" % (self.test_name, self.test_comment)

    class Meta:
        db_table = "release_test"
        verbose_name = "测试详情"
        verbose_name_plural = "测试详情"
