from django.contrib import admin

from .models import BusinessInfo, OperationLog
# Register your models here.


class BusinessInfoAdmin(admin.ModelAdmin):
    list_display = (
        'business',
        'description',
        'current_idc',
        'show_all_idc',
        'script_type',
        'script_dir',
        'script_name',
        'mal_script_type',
        'mal_script_dir',
        'mal_script_name',
    )
    filter_horizontal = ('all_idc', )
    list_filter = (
        'business',
        'description',
        'current_idc',
    )

    search_fields = ('business', 'description')

    def show_all_idc(self, obj):
        return [ item.name for item in obj.all_idc.all()]
    show_all_idc.short_description = "所有机房"


class OperationLogAdmin(admin.ModelAdmin):
    list_display = ('operator', 'business', 'switch_to_idc', 'status')
    search_fields = ('operator', 'business', 'switch_to_idc', 'status')
    list_filter = ('operator', 'business', 'switch_to_idc', 'status')


admin.site.register(BusinessInfo, BusinessInfoAdmin)
admin.site.register(OperationLog, OperationLogAdmin)