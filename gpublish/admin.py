from django.contrib import admin
from gpublish import models
# Register your models here.


class MarkReleaseAdmin(admin.ModelAdmin):
    list_display = ('m_project', 'm_idc', 'm_version', 'm_notes', 'm_time', 'status')
    search_fields = ('m_project', 'm_version')


class TestReleaseAdmin(admin.ModelAdmin):
    list_display = ("test_project", "test_idc", "test_version", "logs", "test_time")
    search_fields = ("test_project", "test_version", "test_time")

admin.site.register(models.MarkRelease, MarkReleaseAdmin)
admin.site.register(models.TestRelease, TestReleaseAdmin)
