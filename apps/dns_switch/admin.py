from django.contrib import admin

from .models import IPInfo, RecordInfo, SwitchLog, DomainInfo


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


class DomainInfoAdmin(admin.ModelAdmin):
    list_display = ('domain', 'description', 'platform')
    list_filter = ('domain', 'description', 'platform')
    search_fields = ('domain', 'description', 'platform')


class RecordInfoAdmin(admin.ModelAdmin):
    list_display = (
        'ip_data',
        'sub_domain',
        'domain_data',
        'record_id',
        'record_status',
    )
    list_filter = (
        'ip_data',
        'sub_domain',
        'domain_data',
        'record_id',
        'record_status'
    )
    search_fields = (
        'ip_data__ip',
        'sub_domain',
        'domain_data__domain',
        'record_id',
        'record_status'
    )


class SwitchLogAdmin(admin.ModelAdmin):
    list_display = (
        'user',
        'record',
        'status',
        'add_time'
    )
    list_filter = (
        'user',
        'status',
        'add_time'
    )
    search_fields = (
        'user',
        'add_time'
    )


admin.site.register(IPInfo, IPInfoAdmin)
admin.site.register(DomainInfo, DomainInfoAdmin)
admin.site.register(RecordInfo, RecordInfoAdmin)
admin.site.register(SwitchLog, SwitchLogAdmin)
