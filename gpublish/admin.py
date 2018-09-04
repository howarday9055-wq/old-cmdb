from django.contrib import admin
from gpublish import models
# Register your models here.


class MarkReleaseAdmin(admin.ModelAdmin):
    list_display = ('m_project',
                    'm_version',
                    'm_notes',
                    'm_time',
                    'author',
                    'if_test',
                    'if_section',
                    'sec_publisher',
                    'if_online',
                    'full_publisher',
                    'finish_time')
    search_fields = ('m_project', 'm_version')


class TestReleaseAdmin(admin.ModelAdmin):
    list_display = ("show_testrelease_version", "test_name", "test_time", "test_comment")

    def show_testrelease_version(self, obj):
        return obj.test_version.m_version
    show_testrelease_version.short_description = "测试版本"

admin.site.register(models.MarkRelease, MarkReleaseAdmin)
admin.site.register(models.TestRelease, TestReleaseAdmin)