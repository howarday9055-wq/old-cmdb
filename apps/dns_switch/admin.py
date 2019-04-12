from django.contrib import admin

from .models import IPInfo, RecordInfo, SwitchLog
# Register your models here.

class IPInfoAdmin(admin.ModelAdmin):
    list_display = (
        "ip",
        "idc",
        "line"
    )
    list_filter = (
        "ip",
        "idc",
        "line"
    )
    search_fields = (
        "ip",
        "idc__name",
        "line"
    )


class RecordInfoAdmin(admin.ModelAdmin):
    list_display = (
        'ip',
        'sub_domain',
        'domain',
        'record_id',
        'record_status',
        'platform'
    )
    list_filter = (
        'ip',
        'sub_domain',
        'domain',
        'record_id',
    )
    search_fields = (
        'ip',
        'sub_domain',
        'domain',
        'record_id',
    )


class SwitchLogAdmin(admin.ModelAdmin):
    list_display = (
        'record',
        'user',
        'status',
        'add_time'
    )
    list_filter = (
        'record',
        'user',
        'status',
        'add_time'
    )
    search_fields = (
        'record__ip',
        'user',
        'add_time'
    )


admin.site.register(IPInfo, IPInfoAdmin)
admin.site.register(RecordInfo, RecordInfoAdmin)
admin.site.register(SwitchLog, SwitchLogAdmin)