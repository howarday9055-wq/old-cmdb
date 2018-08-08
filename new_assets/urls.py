from django.conf.urls import url
from rest_framework.urlpatterns import format_suffix_patterns
from new_assets import views

app_name = "new_assets"

urlpatterns = [
    url(r'^$', views.asset_root),
    url(r'^list/$', views.AssetList.as_view(), name="asset-list"),
    url(r'^detail/(?P<pk>[0-9]+)/$', views.AssetDetail.as_view(), name="asset-detail"),
    url(r'^users/$', views.UserList.as_view(), name="user-list"),
    url(r'^users/(?P<pk>[0-9]+)/$', views.UserDetail.as_view(), name="user-detail"),
]

urlpatterns = format_suffix_patterns(urlpatterns)

