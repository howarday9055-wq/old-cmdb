from django.conf.urls import url
from gpublish import views

app_name = "gpublish"

urlpatterns = [
    url(r'^update/', views.update, name="update"),
    url(r'^submit/project/$', views.post_project, name="post_project"),
    url(r'^list_publish', views.list_publish, name="list_publish"),
    url(r'^do_update/(?P<update_id>[0-9]*)/$', views.do_update, name="do_update"),
    url(r'^show/logs/(?P<version>\w+)/(?P<level>\d{1})/$', views.show_history_logs, name="historyLogs"),
]