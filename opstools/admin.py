from django.contrib import admin
from opstools import models
# Register your models here.


class GameIdAdmin(admin.ModelAdmin):
    list_display = ("game_id", "game_name", "comments")
    search_fields = ("game_id", "game_name")

admin.site.register(models.GameId, GameIdAdmin)
