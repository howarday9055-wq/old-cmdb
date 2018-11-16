from django.contrib import admin
from opstools import models


# Register your models here.


class GameIdAdmin(admin.ModelAdmin):
    list_display = ("game_id", "game_name", "comments")
    search_fields = ("game_id", "game_name")


class AliDNSPodAdmin(admin.ModelAdmin):
    list_display = (
        "rr_name",
        "record_type",
        "idc",
        "line",
        "show_idc_line",
        "value",
        "status",
        "record_id",
        "ttl",
        "co",
        "platform",
        "update_dt"
    )

    def show_idc_line(self, obj):
        return "{}_{}".format(obj.idc, obj.line)

    show_idc_line.short_description = "IDC_LINE"

    search_fields = ("record_id", "rr_name", "value", "idc", "line", "status", "co", "platform")


class OperatorLogAdmin(admin.ModelAdmin):
    list_display = (
        "show_target",
        "log_content",
        "created_dt",
        "show_operator",
    )

    search_fields = (
        "rr_name",
        "value",
        "idc",
        "line",
        "created_dt",
        "log_content",
        "operator"
    )

    def show_target(self, obj):
        return "{} | {} | {}".format(obj.rr_name, obj.idc, obj.co)

    def show_operator(self, obj):
        return obj.operator.first_name

    show_target.short_description = "域名 | 机房 | 运营商"
    show_operator.short_description = "执行者"


class DomainSslInfoAdmin(admin.ModelAdmin):
    list_display = (
        "domain_name",
        "expire_time",
        "expire_days",
        "if_alarm",
        "remarks"
    )
    search_fields = (
        "domain_name",
    )


class ContactInfoAdmin(admin.ModelAdmin):
    list_display = (
        'username',
        'email',
        'telephone'
    )

    search_fields = (
        'username',
        'email',
        'telephone'
    )

admin.site.register(models.GameId, GameIdAdmin)
admin.site.register(models.AliDNSPod, AliDNSPodAdmin)
admin.site.register(models.OperatorLog, OperatorLogAdmin)
admin.site.register(models.DomainSslInfo, DomainSslInfoAdmin)
admin.site.register(models.ContactInfo, ContactInfoAdmin)