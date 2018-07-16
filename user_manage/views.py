from django.shortcuts import render
from django.http import HttpResponse, HttpResponseRedirect
from django.contrib.auth import authenticate
from django.contrib.auth import login as auth_login
from django.contrib.auth import logout as auth_logout
from django.urls import reverse

# Create your views here.

def index(request):
    return render(request, "user_manage/login.html")


def login(request):
    if request.method == "POST":
        username = request.POST.get("username")
        password = request.POST.get("password")
        user = authenticate(username=username, password=password)
        if user is not None:
            auth_login(request, user)
            return HttpResponseRedirect(reverse('gpublish:project_list'))
        else:
            return render(request, "user_manage/login.html", {"message": "用户名或密码不正确"})
    return render(request, "user_manage/login.html")


def logout(request):
    auth_logout(request)
    return HttpResponseRedirect(request.META.get("HTTP_REFERER", "/"))