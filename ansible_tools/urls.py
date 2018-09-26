from django.conf.urls import url
from ansible_tools import views
from ansible_tools import ansible_op

app_name = "ansible_tools"

urlpatterns = [
    url(r'^projects_list/$', views.projects_list, name="projects_list"),
    url(r'^project_create/$', views.project_create, name="project_create"),
    url(r'^project_edit/(?P<id>\d+)/$', views.project_edit, name="project_edit"),
    url(r'^project_delete/(?P<id>\d+)/$', views.project_delete, name="project_delete"),
    url(r'^playbooks_list/$', views.playbooks_list, name="playbooks_list"),
    url(r'^playbook_create/$', views.playbook_create, name="playbook_create"),
    url(r'^playbook_edit/(?P<id>\d+)/$', views.playbook_edit, name="playbook_edit"),
    url(r'^playbook_delete/(?P<id>\d+)/$', views.playbook_delete, name="playbook_delete"),
    url(r'^playbook_execute/(?P<id>\d+)/$', ansible_op.playbook_execute, name="playbook_execute"),

    url(r'^api/projects_name/$', views.ProjectsNameList.as_view(), name="API_ProjectsName_List"),
    url(r'^data/projects_list/$', views.projects_data_list, name="projects_data_list"),
]