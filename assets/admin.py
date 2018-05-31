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
    filter_horizontal = ('project_name', 'service_tags',)

    # 展示多对多关系的内容"project_name.name"
    def show_project_name(self, obj):
        return [project.name for project in obj.project_name.all()]
    show_project_name.short_description = "项目名称"

    # 展示多对多关系的内容"project_name.domain_name
    def show_project_domain_name(self, obj):
        return [project.domain_name + ":" + str(project.port) for project in obj.project_name.all()]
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
    list_display = ('name', 'git_url', 'web_path', 'domain_name', 'cn_name', 'domain_type', 'port', 'test_ip')
    search_fields = ('name', 'domain_name', )


class ReleaseAdmin(admin.ModelAdmin):
    list_display = ('r_project', 'r_idc', 'r_version', 'r_notes', 'r_datetime')
    search_fields = ('r_version', )

admin.site.register(models.Asset, AssetAdmin)
admin.site.register(models.IDC, IDCAdmin)
admin.site.register(models.Service, ServiceAdmin)
admin.site.register(models.Project, ProjectAdmin)
admin.site.register(models.Release, ReleaseAdmin)
