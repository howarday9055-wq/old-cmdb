from rest_framework import serializers
from opstools.models import GameId


class GameIdSerializer(serializers.HyperlinkedModelSerializer):
    url = serializers.HyperlinkedIdentityField(view_name="opstools:gameid-detail")

    class Meta:
        model = GameId
        fields = ("game_id", "game_name", "comments", "url")


