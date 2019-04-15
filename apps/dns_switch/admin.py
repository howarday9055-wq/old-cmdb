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
    list_display = ('domain', 'description')
    list_filter = ('domain', 'description')
    search_fields = ('domain', 'description')


class RecordInfoAdmin(admin.ModelAdmin):
    list_display = (
        'ip_data',
        'sub_domain',
        'domain_data',
        'record_id',
        'record_status',
        'platform'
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
        'record__sub_domain',
        'user',
        'add_time'
    )


admin.site.register(IPInfo, IPInfoAdmin)
admin.site.register(DomainInfo, DomainInfoAdmin)
admin.site.register(RecordInfo, RecordInfoAdmin)
admin.site.register(SwitchLog, SwitchLogAdmin)
