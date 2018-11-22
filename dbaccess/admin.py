from django.contrib import admin
from dbaccess import models

# Register your models here.

class DBAccessHostsAdmin(admin.ModelAdmin):
    list_display = ('ip', 'idc', )
    search_fields = ('ip', )


class DBAccessProjectsAdmin(admin.ModelAdmin):
    list_display = (
        'project',
        'bin_name',
        'description',
        'web_path',
        'git_url',
        'git_branch',
        'show_operator_name',
        'show_developer_name',
        'show_web_hosts',
    )

    search_fields = (
        'project',
        'description',
        'operator',
        'developer'
    )
    filter_horizontal = ('operator', 'developer', 'web_hosts')

    def show_web_hosts(self, obj):
        return [item.ip for item in obj.web_hosts.all()]
    show_web_hosts.short_description = "发布机器"

    def show_operator_name(self, obj):
        return [user.first_name for user in obj.operator.all()]
    show_operator_name.short_description = "运维负责人"

    def show_developer_name(self, obj):
        return [user.first_name for user in obj.developer.all()]
    show_developer_name.short_description = "开发负责人"


class PublishRecordsAdmin(admin.ModelAdmin):
    list_display = (
        'pproject',
        'git_version',
        'web_version',
        'bin_version',
        'pcontent',
        'submit_time',
        'if_test',
        'if_online',
        'plogs',
        'submitter',
        'publisher',
        'finish_time'
    )

    search_fields = (
        'pproject',
        'web_version',
        'bin_version',
        'pcontent',
        'plogs',
        'submitter',
        'publisher'
    )

admin.site.register(models.DBAccessProjects, DBAccessProjectsAdmin)
admin.site.register(models.PublishRecords, PublishRecordsAdmin)
admin.site.register(models.DBAccessHosts, DBAccessHostsAdmin)