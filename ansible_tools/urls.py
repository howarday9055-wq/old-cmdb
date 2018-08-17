from django.conf.urls import url
from ansible_tools import views

app_name = "ansible_tools"

urlpatterns = [
    url(r'^projects_list/$', views.projects_list, name="projects_list"),
    url(r'^project_create/$', views.project_create, name="project_create"),
    url(r'^project_edit/(?P<id>\d+)/$', views.project_edit, name="project_edit"),
    url(r'^project_delete/(?P<id>\d+)/$', views.project_delete, name="project_delete"),

    url(r'^api/projects_name/$', views.ProjectsNameList.as_view(), name="API_ProjectsName_List"),
    url(r'^data/projects_list/$', views.projects_data_list, name="projects_data_list"),
]