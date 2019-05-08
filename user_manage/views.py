from django.shortcuts import render
from django.http import HttpResponse, HttpResponseRedirect
from django.contrib.auth import authenticate
from django.contrib.auth import login as auth_login
from django.contrib.auth import logout as auth_logout
from django.urls import reverse
from django.contrib.auth.models import User
from django.contrib.auth.decorators import login_required
import json

# Create your views here.

def index(request):
    return render(request, "user_manage/login.html")


def login(request):
    if request.method == "GET":
        return render(request, 'user_manage/login.html', locals())
    if request.method == "POST":
        username = request.POST.get("username")
        password = request.POST.get("password")
        user = authenticate(username=username, password=password)
        if user is not None:
            auth_login(request, user)
            redirect_url = reverse('gpublish:submit_release')
            next_url = request.POST.get('next').strip()
            # return HttpResponseRedirect(request.POST.get('next', redirect_url))
            if next_url:
                return HttpResponseRedirect(next_url)
            else:
                return HttpResponseRedirect(redirect_url)
        else:
            return render(request, "user_manage/login.html", {"message": "用户名或密码不正确"})


def logout(request):
    auth_logout(request)
    return HttpResponseRedirect(request.META.get("HTTP_REFERER", "/"))

@login_required
def get_username(request):
    username = request.user.username
    user_ins = User.objects.get(username=username)
    user_dict = {
        "name_cn": user_ins.first_name,
        "name_en": user_ins.username,
    }
    return HttpResponse(json.dumps(user_dict))