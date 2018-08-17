from django.shortcuts import render, redirect
from django.shortcuts import get_object_or_404
from django.urls import reverse
from django.http import JsonResponse, HttpResponse
from ansible_tools.serializers import ProjectsNameSerializer
from ansible_tools.models import ProjectsName
from rest_framework import generics, permissions, authentication
import logging
from django.contrib.auth.models import User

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


def projects_list(request):
    if request.method == "GET":
        projects_query_set = ProjectsName.objects.all()
        return render(request, 'ansible_tools/projects_list.html', locals())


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
                name = name,
                repository_type = repository_type,
                if_update = if_update,
                notes = notes
            )
            user = User.objects.get(username=request.user.username)
            project_ins.owner = user
            project_ins.save()
            msg = "新增项目成功"
        except Exception as e:
            msg = "新增项目失败，原因：%s" % e
            logger.error(msg)
        return redirect(reverse("ansible_tools:projects_list"))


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
            query_set = ProjectsName.objects.filter(pk=id).update(
                name=name,
                repository_type=repository_type,
                if_update=if_update,
                notes=notes,
                owner=user
            )
            msg = "更新成功"
        except Exception as e:
            msg = "更新失败，原因：%s" % e
            logger.error('id: {id}, {msg}'.format(id=id, msg=msg))
        return JsonResponse({"msg": msg})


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


