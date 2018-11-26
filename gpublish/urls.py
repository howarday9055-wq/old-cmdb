from django.conf.urls import url
from gpublish import views

app_name = "gpublish"

urlpatterns = [
    url(r'^test_update/$', views.test_update, name="test_update"),
    url(r'^apply_release/$', views.apply_release, name='apply_release'),
    url(r'^submit_release/', views.submit_release, name="submit_release"),
    url(r'^(?P<project>[-\w\W]+)/show_idc/$', views.show_idc, name="show_idc"),
    url(r'^publish_list/$', views.publish_list, name="publish_list"),
    url(r'^publish_list/(?P<project>[-\w\W]*)/$', views.publish_list, name="publish_list"),
    url(r'^test_review/(?P<project>[-\w\W]*)/(?P<version>\w*)/$', views.test_review, name="test_review"),
    url(r'^full_release/(?P<update_id>[0-9]*)/$', views.full_release, name="full_release"),
    url(r'^partial_release/(?P<update_id>[0-9]*)/$', views.partial_release, name="partial_release"),
    url(r'^show_sec_logs/(?P<project>[-\w\W]*)/(?P<version>\w+)/$', views.show_sec_logs, name="show_sec_logs"),
    # url(r'^show_all_logs/(?P<version>\w+)/(?P<strtime>\d{4}\S\d{2}\S\d{2}\s\d{2}:\d{2}:\d{2})/$', views.show_all_logs, name="show_all_logs"),
    url(r'^show_all_logs/(?P<project>[-\w\W]*)/(?P<version>\w+)/$', views.show_all_logs, name="show_all_logs"),
    url(r'^all/project_list/$', views.project_list, name="project_list"),
    url(r'^get_review_data/(?P<version>\w+)/$', views.get_review_data, name="get_review_data"),
]
