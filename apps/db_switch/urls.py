from django.conf.urls import url, include

from rest_framework.routers import DefaultRouter

from . import views

router = DefaultRouter()
router.register(r'switchdb', views.DataListViewSet, base_name='switchdb')

urlpatterns = [
    url(r'^home/$', views.HomeView.as_view(), name="home"),
    url(r'^test_vue/$', views.TestView.as_view(), name="test"),
    url(r'^switch_master_slave/$', views.SwitchMasterSlaveView.as_view(), name="switch_master_slave"),

    # api
    url(r'^api/', include(router.urls)),
    url(r'^api-auth/', include('rest_framework.urls', namespace='rest_framework')),
]
