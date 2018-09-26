from django.contrib import admin
from ansible_tools import models


# Register your models here.


class ProjectsNameAdmin(admin.ModelAdmin):
    model = models.ProjectsName
    list_display = (
        "name",
        "repository_type",
        "if_update",
        "show_name_cn",
        "create_dt",
        "update_dt",
        "notes"
    )
    list_filter = (
        "name",
        "repository_type",
    )
    search_fields = (
        "name",
        "repository_type",
        "if_update",
        "notes",
        "owner__username",
        "create_dt",
        "update_dt"
    )

    def show_name_cn(self, obj):
        return obj.owner.first_name

    show_name_cn.short_description = "创建者"


class PlaybooksAdmin(admin.ModelAdmin):
    list_display = (
        "name",
        "show_project_name",
        "inventory_source",
        "inventory_place",
        "playbook",
        "extra_vars",
        "show_label_name",
        "create_dt",
        "update_dt"
    )

    list_filter = (
        "name",
        "inventory_source",
        "inventory_place",
        "playbook"
    )

    search_fields = (
        "name",
        "project__name",
        "inventory_source",
        "inventory_place",
        "playbook",
        "create_dt",
        "update_dt",
    )

    filter_horizontal = ("label",)

    def show_project_name(self, obj):
        return obj.project.name

    show_project_name.short_description = "项目"

    def show_label_name(self, obj):
        return [label_ins.name for label_ins in obj.label.all()]

    show_label_name.short_description = "标签"


class PlaybookLabelAdmin(admin.ModelAdmin):
    list_display = ("label",)
    search_fields = ("label",)
    list_filter = ("label",)


class InventoryGroupsAdmin(admin.ModelAdmin):
    list_display = (
        'g_name',
        'show_host',
        'g_vars'
    )
    empty_value_display = '-无-'

    def show_host(self, obj):
        return [host_item.private_ip1 for host_item in obj.host.all()]

    show_host.short_description = "主机"

    search_fields = ('g_name',)
    filter_horizontal = ('host',)
    # 页面顶部显示保存按钮
    save_on_top = True


class HistoryAdmin(admin.ModelAdmin):
    list_display = (
        'show_executor',
        'exe_playbook',
        'status',
        'create_dt'
    )

    def show_executor(self, obj):
        return obj.executor.first_name
    show_executor.short_description = "执行者"

    search_fields = ('executor', 'status', 'create_dt')

admin.site.register(models.ProjectsName, ProjectsNameAdmin)
admin.site.register(models.Playbooks, PlaybooksAdmin)
admin.site.register(models.PlaybookLabel, PlaybookLabelAdmin)
admin.site.register(models.InventoryGroups, InventoryGroupsAdmin)
admin.site.register(models.History, HistoryAdmin)
