from django.conf.urls import url
from gpublish import views

app_name = "gpublish"

urlpatterns = [
    url(r'^test_update/$', views.test_update, name="test_update"),
    url(r'^update/', views.update, name="update"),
    url(r'^(?P<project>[-\w\W]+)/show_idc/$', views.show_idc, name="show_idc"),
    url(r'^list_publish/$', views.list_publish, name="list_publish"),
    url(r'^list_publish/(?P<project>[-\w\W]*)/$', views.list_publish, name="list_publish"),
    url(r'^test_review/(?P<version>\w*)/$', views.test_review, name="test_review"),
    url(r'^do_update/(?P<update_id>[0-9]*)/$', views.do_update, name="do_update"),
    url(r'^section_update/(?P<update_id>[0-9]*)/$', views.section_update, name="section_update"),
    url(r'^show_sec_logs/(?P<project>[-\w\W]*)/(?P<version>\w+)/$', views.show_sec_logs, name="show_sec_logs"),
    url(r'^show_all_logs/(?P<version>\w+)/(?P<strtime>\d{4}\S\d{2}\S\d{2}\s\d{2}:\d{2}:\d{2})/$', views.show_all_logs, name="show_all_logs"),
    url(r'^all/project_list/$', views.project_list, name="project_list"),
    url(r'^get_review_data/(?P<version>\w+)/$', views.get_review_data, name="get_review_data"),
]
