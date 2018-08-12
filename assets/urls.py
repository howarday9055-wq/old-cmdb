from django.conf.urls import url
from assets import views

app_name = "assets"

urlpatterns = [
    url(r'^index/', views.index, name="index"),
    url(r'^alist/', views.alist, name="alist"),
    url(r'^dashboard/', views.dashboard, name="dashboard"),
    url(r'^detail/(?P<asset_id>[0-9]+)/$', views.detail, name="detail"),
    url(r'^detail/(?P<pri_ip>\d{1,3}\S\d{1,3}\S\d{1,3}\S\d{1,3})/$', views.asset_detail, name="asset_detail"),
    url(r'^$', views.index),

    url(r'^add_asset/', views.add_asset, name="add_asset"),
    url(r'^edit_asset/(?P<pri_ip>\d{1,3}\S\d{1,3}\S\d{1,3}\S\d{1,3})/$', views.edit_asset, name="edit_asset"),
    url(r'^delete_asset/(?P<pri_ip>\d{1,3}\S\d{1,3}\S\d{1,3}\S\d{1,3})/$', views.delete_asset, name="delete_asset"),
    url(r'^auto/addAssets/$', views.autoadd, name="autoadd"),
    url(r'^assets_exception_report/$', views.assets_exception_report),
]