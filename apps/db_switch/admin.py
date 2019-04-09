from django.contrib import admin

from db_switch.models import SwitchDB
# Register your models here.

class SwitchDBAdmin(admin.ModelAdmin):
    list_display = (
        'name',
        'description',
        'idc1_hosts',
        'idc2_hosts',
        'idc1',
        'idc2',
        'current_idc'
    )
    list_filter = (
        'name',
        'description',
        'idc1_hosts',
        'idc2_hosts',
        'idc1',
        'idc2',
        'current_idc'
    )
    search_fields = (
        'name',
        'description',
        'idc1_hosts',
        'idc2_hosts',
        'idc1__name',
        'idc2__name',
        'current_idc__name'
    )
    filter_horizontal = ('business_hosts', )

admin.site.register(SwitchDB, SwitchDBAdmin)