from django.conf.urls import url
from rest_framework.urlpatterns import format_suffix_patterns
from new_assets import views

app_name = "new_assets"

urlpatterns = [
    url(r'^list/$', views.assets_list),
    url(r'^detail/(?P<pk>[0-9]+)/$', views.assets_detail),
]

urlpatterns = format_suffix_patterns(urlpatterns)

