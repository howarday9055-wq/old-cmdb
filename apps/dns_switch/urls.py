from django.conf.urls import url, include

from rest_framework.routers import DefaultRouter

from . import views

router = DefaultRouter()
router.register(r'record_info', views.RecordInfoViewset, base_name="record_info")
router.register(r'domain_info', views.DomainInfoViewset, base_name="domain_info")
router.register(r'switch_log', views.SwitchLogViewset, base_name="switch_log")

urlpatterns = [
    url(r'^home/$', views.HomeView.as_view(), name="home"),
    url(r'^aliyun/$', views.AliYunView.as_view(), name='aliyun'),
    url(r'^dnspod/$', views.DNSPodView.as_view(), name='dnspod'),
    url(r'^(?P<platform>[-\w\W]*)/record_info/$', views.RetrieveRecordInfoView.as_view(), name='record_info'),

    #api
    url(r'^api/', include(router.urls)),
    url(r'^api-auth/', include('rest_framework.urls', namespace='rest_framework')),
]
