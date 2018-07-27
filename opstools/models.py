from django.db import models

# Create your models here.


class GameId(models.Model):
    game_id = models.PositiveIntegerField(verbose_name="游戏ID", unique=True)
    game_name = models.CharField(verbose_name="游戏名称", max_length=256)
    comments = models.CharField(verbose_name="备注", max_length=256, blank=True, null=True)

    def __str__(self):
        return "%s--%s" % (self.id, self.game_name)

    class Meta:
        db_table = "opstools_gameid"
        verbose_name = "游戏ID表"
        verbose_name_plural = "游戏ID表"
