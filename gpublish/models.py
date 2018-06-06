from django.db import models

# Create your models here.


class MarkRelease(models.Model):
    publish_level_choice = (
        (0, "线上"),
        (1, "灰度"),
    )
    m_project = models.CharField(max_length=128, verbose_name="发布项目", blank=True)
    m_idc = models.CharField(max_length=32, verbose_name="发布机房", blank=True, null=True)
    m_version = models.CharField(max_length=64, verbose_name="发布版本", blank=True)
    m_notes = models.TextField(verbose_name="发布日志", blank=True, null=True)
    m_time = models.DateTimeField(verbose_name="提交时间", auto_now_add=True)
    status = models.BooleanField(verbose_name="是否发布", default=False)
    p_version = models.CharField(max_length=64, verbose_name="回滚版本", blank=True, null=True)
    git_url = models.URLField(max_length=256, verbose_name="代码仓库地址", blank=True)
    web_path = models.CharField(max_length=256, verbose_name="代码本地地址", blank=True)
    level = models.SmallIntegerField(choices=publish_level_choice, default=0, verbose_name="发布级别")

    def __str__(self):
        return "%s--%s--%s" % (self.m_project, self.m_idc, self.m_version)

    class Meta:
        db_table = "release_markrelease"
        verbose_name = "发布提交"
        verbose_name_plural = "发布提交"