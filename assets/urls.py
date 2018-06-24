from django.conf.urls import url
from assets import views

app_name = "assets"

urlpatterns = [
    url(r'^index/', views.index, name="index"),
    url(r'^alist/', views.alist, name="alist"),
    url(r'^dashboard/', views.dashboard, name="dashboard"),
    url(r'^detail/(?P<asset_id>[0-9]+)/$', views.detail, name="detail"),
    url(r'^$', views.index),

    url(r'^add/', views.add, name="add"),
    url(r'^edit/(?P<row_id>[0-9]+)/$', views.edit, name="edit"),
    url(r'^delete/', views.delete, name="delete"),
    url(r'^auto/addAssets/$', views.autoadd, name="autoadd"),
]