from django.contrib import admin
from gpublish import models
# Register your models here.


class MarkReleaseAdmin(admin.ModelAdmin):
    list_display = ('m_project', 'm_version', 'm_notes', 'm_time', 'author', 'if_section', 'sec_publisher', 'if_online',
                    'full_publisher')
    search_fields = ('m_project', 'm_version')


admin.site.register(models.MarkRelease, MarkReleaseAdmin)
