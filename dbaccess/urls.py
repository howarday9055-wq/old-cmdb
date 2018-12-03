from django.conf.urls import url
from dbaccess import views

app_name = "dbaccess"

urlpatterns = [
    url(r'^list/publishes/$', views.db_publishes_list, name='db_publishes_list'),
    url(r'^list/publishes/(?P<git_commit>\w+)$', views.db_publishes_list, name='db_publishes_list'),

    url(r'^submit/release/$', views.submit_release, name='submit_release'),
    url(r'^list/projects/$', views.db_projects_list, name='db_projects_list'),
    url(r'^release/sub_projects/(?P<project>[-\w\W]*)/(?P<git_commit>\w+)/$', views.release_details, name='release_details'),

    url(r'^list/(?P<published>\w+)_hosts/(?P<sub_project>[-\w\W]*)/(?P<git_commit>\w+)/$', views.list_hosts, name='list_hosts'),
    url(r'^show/published_logs/(?P<sub_project>[-\w\W]*)/(?P<git_commit>\w+)/$', views.show_logs, name='show_logs'),
    url(r'^show/(?P<project>[-\w\W]*)/sub_projects/$', views.show_sub_projects, name='show_sub_projects'),
]