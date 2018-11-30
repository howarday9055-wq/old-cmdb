from django.conf.urls import url
from dbaccess import views

app_name = "dbaccess"

urlpatterns = [
    url(r'^list/publishes/$', views.db_publishes_list, name='db_publishes_list'),
    url(r'^list/publishes/(?P<git_commit>\w+)$', views.db_publishes_list, name='db_publishes_list'),

    url(r'^submit/release/$', views.submit_release, name='submit_release'),
    url(r'^list/projects/$', views.db_projects_list, name='db_projects_list'),
    url(r'^release/sub_projects/(?P<project>[-\w\W]*)/(?P<git_commit>\w+)/$',
        views.release_details, name='release_details'),
]