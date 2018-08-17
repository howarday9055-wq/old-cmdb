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
        "owner__username"
    )

    def show_name_cn(self, obj):
        return obj.owner.first_name
    show_name_cn.short_description = "创建者"


class ProjectsTemplateAdmin(admin.ModelAdmin):
    pass

admin.site.register(models.ProjectsName, ProjectsNameAdmin)
