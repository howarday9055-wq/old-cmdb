"""giant_autoops URL Configuration

The `urlpatterns` list routes URLs to views. For more information please see:
    https://docs.djangoproject.com/en/1.10/topics/http/urls/
Examples:
Function views
    1. Add an import:  from my_app import views
    2. Add a URL to urlpatterns:  url(r'^$', views.home, name='home')
Class-based views
    1. Add an import:  from other_app.views import Home
    2. Add a URL to urlpatterns:  url(r'^$', Home.as_view(), name='home')
Including another URLconf
    1. Import the include() function: from django.conf.urls import url, include
    2. Add a URL to urlpatterns:  url(r'^blog/', include('blog.urls'))
"""
from django.conf.urls import url
from django.conf.urls import include
from django.conf.urls.static import static
from django.contrib import admin
from user_manage import views
from giant_autoops import settings
from django.contrib.auth import views as auth_views

urlpatterns = [
    url(r'^Gadmin/', admin.site.urls),
    url(r'^assets/', include('assets.urls', namespace="assets")),
    url(r'^gpublish/', include('gpublish.urls', namespace="gpublish")),
    url(r'^opstools/', include('opstools.urls', namespace="opstools")),
    url(r'^ansible_tools/', include('ansible_tools.urls', namespace="ansible_tools")),
    url(r'^new_assets/', include('new_assets.urls', namespace="new_assets")),
    url(r'^dbaccess/', include('dbaccess.urls', namespace='dbaccess')),
    url(r'^api-auth/', include('rest_framework.urls', namespace='rest_framework')),
    url(r'^db_switch/', include('db_switch.urls', namespace="db_switch")),
    url(r'^dns_switch/', include('dns_switch.urls', namespace='dns_switch')),
    # url(r'^dns_switch', include('new_dns_switch.urls', namespace='dns_switch')),
    url(r'^login/', views.login),
    url(r'^logout/', views.logout),
    url(r'^$', views.index),
    url(r'^accounts/login/$', views.login),
    url(r'^change-password/$', auth_views.PasswordChangeView.as_view(template_name="user_manage/password_change_form.html"), name="password_change"),
    url(r'^password_change/done/$', auth_views.PasswordChangeDoneView.as_view(template_name="user_manage/password_change_done.html"), name="password_change_done"),
    url(r'^get_username/$', views.get_username, name="get_username"),
]

urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
