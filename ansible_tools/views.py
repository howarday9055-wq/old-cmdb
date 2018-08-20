from django.shortcuts import render, redirect
from django.shortcuts import get_object_or_404
from django.urls import reverse
from django.http import JsonResponse, HttpResponse
from ansible_tools.serializers import ProjectsNameSerializer
from ansible_tools.models import *
from rest_framework import generics, permissions, authentication
import logging
import json
from django.contrib.auth.models import User
from django.contrib import messages
from rest_framework.parsers import JSONParser
from django.contrib.auth.decorators import login_required

logger = logging.getLogger("ansible_tools")

# Create your views here.


class CsrfExemptSessionAuthentication(authentication.SessionAuthentication):

    def enforce_csrf(self, request):
        return


class ProjectsNameList(generics.ListCreateAPIView):
    queryset = ProjectsName.objects.all()
    serializer_class = ProjectsNameSerializer
    permission_classes = (permissions.IsAuthenticatedOrReadOnly, )
    authentication_classes = (authentication.BasicAuthentication, CsrfExemptSessionAuthentication)

    def perform_create(self, serializer):
        serializer.save(owner=self.request.user)


def projects_data_list(request):
    if request.method == "GET":
        query_set = ProjectsName.objects.all()
        serializer = ProjectsNameSerializer(instance=query_set, many=True)
        return JsonResponse({"data": serializer.data}, status=200)


@login_required
def projects_list(request):
    if request.method == "GET":
        storage = messages.get_messages(request)
        for message in storage:
            print(message)
        projects_query_set = ProjectsName.objects.all()
        return render(request, 'ansible_tools/projects_list.html', locals())


@login_required
def project_create(request):
    if request.method == "GET":
        return render(request, "ansible_tools/project_create.html", locals())

    if request.method == "POST":
        name = request.POST.get("project_name")
        repository_type = request.POST.get("repository_type")
        if_update = request.POST.get("if_update", "off")
        notes = request.POST.get("notes", "")
        if if_update == "off":
            if_update = False
        else:
            if_update = True

        try:
            project_ins = ProjectsName(
                name=name,
                repository_type=repository_type,
                if_update=if_update,
                notes=notes
            )
            user = User.objects.get(username=request.user.username)
            project_ins.owner = user
            project_ins.save()
            msg = "新增项目成功"
            logger.info(json.dumps(request.POST, indent=4))
            messages.add_message(request, messages.INFO, msg)
        except Exception as e:
            msg = "新增项目失败，原因：%s" % e
            logger.error(msg)
            logger.info(json.dumps(request.POST, indent=4))
            messages.add_message(request, messages.ERROR, msg)
        return redirect(reverse("ansible_tools:projects_list"))


@login_required
def project_edit(request, id):
    if request.method == "GET":
        project_ins = get_object_or_404(ProjectsName, pk=id)
        return render(request, "ansible_tools/project_edit.html", locals())

    if request.method == "POST":
        name = request.POST.get("project_name")
        repository_type = request.POST.get("repository_type")
        if_update = request.POST.get("if_update", "off")
        notes = request.POST.get("notes", "")
        if if_update == "off":
            if_update = False
        else:
            if_update = True

        try:
            user = User.objects.get(username=request.user.username)
            ProjectsName.objects.filter(pk=id).update(
                name=name,
                repository_type=repository_type,
                if_update=if_update,
                notes=notes,
                owner=user
            )
            msg = "更新成功"
            logger.info(json.dumps(request.POST, indent=4))
        except Exception as e:
            msg = "更新失败，原因：%s" % e
            logger.error('id: {id}, {msg}'.format(id=id, msg=msg))
            logger.info(json.dumps(request.POST, indent=4))
        return JsonResponse({"msg": msg})


@login_required
def project_delete(request, id):
    if request.method == "GET":
        try:
            query_set = ProjectsName.objects.filter(pk=id)
            query_set.delete()
            message = "project(id: %s)已删除" % id
            logger.info(message)
        except Exception as e:
            message = "project(id: %s)删除...失败, 原因：%s" % e
            logger.error(message)

        return JsonResponse({'msg': message})


@login_required
def playbooks_list(request):
    if request.method == "GET":
        playbooks_query_set = Playbooks.objects.all()
        return render(request, "ansible_tools/playbooks_list.html", locals())


@login_required
def playbook_create(request):
    if request.method == "GET":
        projects_set = ProjectsName.objects.all()
        return render(request, "ansible_tools/playbook_create.html", locals())
    
    if request.method == "POST":
        playbook_name = request.POST.get("playbook_name")
        project_name = request.POST.get("project_name")
        inventory_source = request.POST.get("inventory_source")
        inventory_file = request.POST.get("inventory_file")
        playbook = request.POST.get("playbook")
        extra_vars = request.POST.get("extra_vars")

        try:
            playbook_ins = Playbooks(
                name=playbook_name,
                inventory_source=inventory_source,
                inventory_place=inventory_file,
                playbook=playbook,
                extra_vars=extra_vars
            )
            playbook_ins.project = ProjectsName.objects.get(name=project_name)
            playbook_ins.save()
            msg = "新增playbook(id: %s)成功" % Playbooks.objects.latest("create_dt").id
            logger.info(json.dumps(request.POST, indent=4))
            messages.add_message(request, messages.INFO, msg)
        except Exception as e:
            msg = "新增playbook失败，原因: %s" % e
            logger.error(msg)
            logger.info(json.dumps(request.POST, indent=4))
            messages.add_message(request, messages.INFO, msg)
        return redirect("ansible_tools:playbooks_list")


@login_required
def playbook_edit(request, id):
    if request.method == "GET":
        projects_set = ProjectsName.objects.all()
        playbook_ins = get_object_or_404(Playbooks, pk=id)
        return render(request, "ansible_tools/playbook_edit.html", locals())
    if request.method == "POST":
        playbook_name = request.POST.get("playbook_name")
        project_name = request.POST.get("project_name")
        inventory_source = request.POST.get("inventory_source")
        inventory_file = request.POST.get("inventory_file")
        playbook = request.POST.get("playbook")
        extra_vars = request.POST.get("extra_vars")

        try:
            playbook_ins = Playbooks.objects.filter(pk=id).update(
                name=playbook_name,
                inventory_source=inventory_source,
                project=ProjectsName.objects.get(name=project_name),
                inventory_place=inventory_file,
                playbook=playbook,
                extra_vars=extra_vars
            )
            msg = "更新成功"
            logger.info(msg)
            logger.info(json.dumps(request.POST, indent=4))
        except Exception as e:
            msg = "更新失败，原因：%s" % e
            logger.error('id: {id}, {msg}'.format(id=id, msg=msg))
            logger.error(json.dumps(request.POST, indent=4))
        return JsonResponse({"msg": msg})


@login_required
def playbook_delete(request, id):
    if request.method == "GET":
        try:
            query_set = Playbooks.objects.filter(pk=id)
            query_set.delete()
            message = "playbook(id: %s)已删除" % id
            logger.info(message)
        except Exception as e:
            message = "playbook(id: %s)删除...失败, 原因：%s" % e
            logger.error(message)

        return JsonResponse({'msg': message})
