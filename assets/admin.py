# -*- coding: utf-8 -*-
from __future__ import unicode_literals

from django.contrib import admin

# Register your models here.

from assets import models


class AssetAdmin(admin.ModelAdmin):
    list_display = (
        'hostname',
        'private_ip1',
        'show_project_name',
        'show_project_domain_name',
        'show_project_cn_name',
    )
    list_filter = ('asset_type', 'private_ip1', 'service_tags', )
    search_fields = ('hostname', 'private_ip1', 'project_name__name', 'idc__name')
    filter_horizontal = ('service_tags', )
    filter_vertical = ("project_name", )

    # 展示多对多关系的内容"project_name.name"
    def show_project_name(self, obj):
        return [project.alias_name for project in obj.project_name.all()]
    show_project_name.short_description = "项目名称"

    # 展示多对多关系的内容"project_name.domain_name
    def show_project_domain_name(self, obj):
        # return [project.domain_name + ":" + str(project.port) for project in obj.project_name.all()]
        return [project.domain_name for project in obj.project_name.all()]
    show_project_domain_name.short_description = "域名"

    # 展示多对多关系的内容"project_name.cn_name
    def show_project_cn_name(self, obj):
        return [project.cn_name for project in obj.project_name.all()]
    show_project_cn_name.short_description = "项目简介"


class IDCAdmin(admin.ModelAdmin):
    list_display = ('name', 'memo', )


class ServiceAdmin(admin.ModelAdmin):
    list_display = ('name', )


class ProjectAdmin(admin.ModelAdmin):
    list_display = ('alias_name', 'name', 'cn_name', 'git_url', 'git_branch', 'web_path', 'test_ip',
                    'show_operator_name', 'show_developer_name', 'section_ip')
    search_fields = ('name', 'domain_name', 'cn_name', 'section_ip', 'test_ip', 'git_url', 'web_path',
                     'operator__first_name', 'developer__first_name')
    filter_horizontal = ('operator', 'developer')

    def show_operator_name(self, obj):
        return [user.first_name for user in obj.operator.all()]
    show_operator_name.short_description = "运维负责人"

    def show_developer_name(self, obj):
        return [user.first_name for user in obj.developer.all()]
    show_developer_name.short_description = "开发负责人"


admin.site.register(models.Asset, AssetAdmin)
admin.site.register(models.IDC, IDCAdmin)
admin.site.register(models.Service, ServiceAdmin)
admin.site.register(models.Project, ProjectAdmin)
