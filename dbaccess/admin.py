from django.contrib import admin
from dbaccess import models

# Register your models here.

class DBHostsAdmin(admin.ModelAdmin):
    list_display = ('ip', 'idc', )
    search_fields = ('ip', )


class DBSubProjectsAdmin(admin.ModelAdmin):
    list_display = (
        'sub_project',
        'description',
        'bin_name',
        'web_base_dir',
        'command_list',
        'show_web_hosts'
    )
    search_fields = (
        'sub_project',
        'description',
        'bin_name',
        'web_base_dir'
    )
    filter_horizontal = ('web_hosts', )

    def show_web_hosts(self, obj):
        return [host.ip for host in obj.web_hosts.all()]
    show_web_hosts.short_description = "发布机器"


class DBProjectsAdmin(admin.ModelAdmin):
    list_display = (
        'project',
        'description',
        'git_url',
        'git_branch',
        'show_operator_name',
        'show_developer_name',
        'show_sub_projects'
    )

    search_fields = (
        'project',
        'description',
        'git_url',
        'git_branch',
        'operator',
        'developer'
    )
    filter_horizontal = ('operator', 'developer', 'sub_project')

    def show_sub_projects(self, obj):
        return [sub_project.sub_project for sub_project in obj.sub_project.all()]
    show_sub_projects.short_description = "子项目"

    def show_operator_name(self, obj):
        return [user.first_name for user in obj.operator.all()]
    show_operator_name.short_description = "运维负责人"

    def show_developer_name(self, obj):
        return [user.first_name for user in obj.developer.all()]
    show_developer_name.short_description = "开发负责人"


class ProjectSubmitRecordsAdmin(admin.ModelAdmin):
    list_display = (
        'project',
        'git_version',
        'date_version',
        'bin_version',
        'content',
        'submit_time',
        'submitter'
    )

    search_fields = (
        'project',
        'git_version',
        'date_version',
        'bin_version',
        'content',
        'submit_time',
        'submitter'
    )
    

class SubProjectPublishRecordsAdmin(admin.ModelAdmin):
    list_display = (
        'parent_project',
        'sub_project',
        'git_commit',
        'show_web_hosts',
        'publisher',
        'if_finish',
        'finish_time'
    )
    search_fields = (
        'parent_project',
        'sub_project',
        'finish_time',
        'git_commit',
        'if_finish'
    )

    def show_web_hosts(self, his):
        return [host.ip for host in his.web_hosts.all()]
    show_web_hosts.short_description = "已发布的机器"

admin.site.register(models.DBHosts, DBHostsAdmin)
admin.site.register(models.DBProjects, DBProjectsAdmin)
admin.site.register(models.DBSubProjects, DBSubProjectsAdmin)
admin.site.register(models.ProjectSubmitRecords, ProjectSubmitRecordsAdmin)
admin.site.register(models.SubProjectPublishRecords, SubProjectPublishRecordsAdmin)