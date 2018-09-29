from django.conf.urls import url, include
from opstools import views
from rest_framework import routers

app_name = "opstools"

router = routers.DefaultRouter()
router.register(r'gameids', views.GameIdViewSet)

urlpatterns = [
    url(r'^', include(router.urls)),
    url(r'^api-auth/', include('rest_framework.urls', namespace='rest_framework')),
    url(r'^show_game_id/$', views.show_game_id, name="show_game_id"),
    url(r'^get_game_data/', views.get_game_data, name="get_game_data"),
    url(r'^add_game_id', views.add_game_id, name="add_game_id"),
    url(r'^edit_game_id/(?P<gameid>[0-9]*)/$', views.edit_game_id, name="edit_game_id"),
    url(r'^del_game_id/(?P<gameid>[0-9]*)/$', views.del_game_id, name="del_game_id"),

    url(r'^mobile/$', views.mobile_index, name="mobile_index"),
    url(r'^mobile/ali/switch_dns/(?P<flag>\w+)/$', views.switch_dns_ali, name="switch_dns_ali"),
    url(r'^mobile/dnspod/switch_dns/(?P<flag>\w+)/$', views.switch_dns_pod, name="switch_dns_pod"),

    url(r'^show_game_daily_report/(?P<dt>\d{8})/$', views.show_game_daily_report, name="show_game_daily_report"),
    url(r'^show_elk_daily_report/(?P<dt>\d{8})/$', views.show_elk_daily_report, name="show_elk_daily_report"),
    url(r'^get_elk_data/$', views.get_elk_data, name="get_elk_data"),
]
