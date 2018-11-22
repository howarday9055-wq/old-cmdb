from django.conf.urls import url
from dbaccess import views

app_name = "dbaccess"

urlpatterns = [
    url(r'^list/projects/$', views.db_projects_list, name='db_projects_list'),
    url(r'^list/publishes/$', views.db_publishes_list, name='db_publishes_list'),
    url(r'^list/publishes/(?P<project>[-\w\W]*)$', views.db_publishes_list, name='db_publishes_list'),

    url(r'^submit/release/$', views.submit_release, name='submit_release'),
    url(r'^release/project/(?P<project_id>[0-9]*)/$', views.release_project, name='release_project'),
]