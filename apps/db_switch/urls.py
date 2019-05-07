from django.conf.urls import url, include

from rest_framework.routers import DefaultRouter

from . import views

router = DefaultRouter()
router.register(r'business_info', views.BusinessInfoViewset, base_name='business_info')

urlpatterns = [
    url(r'^ms_home/$', views.MSHomeView.as_view(), name="ms_home"),
    url(r'^mal_home/$', views.MalHomeView.as_view(), name="mal_home"),
    url(r'^switch_master_slave/$', views.SwitchMasterSlaveView.as_view(), name="switch_master_slave"),
    url(r'^switch_trouble_room/$', views.SwitchTroubleRoomView.as_view(), name="switch_trouble_room"),
    url(r'^update_midc', views.UpdateMasterIDCView.as_view(), name="update_midc"),

    # api
    url(r'^api/', include(router.urls)),
    url(r'^api-auth/', include('rest_framework.urls', namespace='rest_framework')),
    url(r'^get_format_data/$', views.GetFormatDataView.as_view(), name="get_format_data")
]