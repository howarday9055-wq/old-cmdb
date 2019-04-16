from django.contrib import admin

from db_switch.models import SwitchDB, Passport
# Register your models here.

class SwitchDBAdmin(admin.ModelAdmin):
    list_display = (
        'name',
        'description',
        'idc1_hosts',
        'idc2_hosts',
        'idc3_hosts',
        'idc1',
        'idc2',
        'idc3',
        'current_idc'
    )
    list_filter = (
        'name',
        'description',
        'idc1_hosts',
        'idc2_hosts',
        'idc3_hosts',
        'idc1',
        'idc2',
        'idc3',
        'current_idc'
    )
    search_fields = (
        'name',
        'description',
        'idc1_hosts',
        'idc2_hosts',
        'idc3_hosts',
        'idc1__name',
        'idc2__name',
        'idc3__name',
        'current_idc__name'
    )
    filter_horizontal = ('business_hosts', )


class PassportAdmin(admin.ModelAdmin):
    list_display = ('pid', 'port', 'user', 'password', 'name', 'description')
    list_filter = ('pid', 'port', 'user', 'password', 'name', 'description')
    search_fields = ('pid', 'port', 'user', 'password', 'name', 'description')


admin.site.register(SwitchDB, SwitchDBAdmin)
admin.site.register(Passport, PassportAdmin)