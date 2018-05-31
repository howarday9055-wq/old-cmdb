from django.shortcuts import render
from django.shortcuts import get_object_or_404
from django.http import HttpResponse
from django.http import HttpResponseRedirect
from django.contrib.auth.decorators import login_required
from assets.models import Asset
from assets.models import Project
from assets.models import IDC
from gpublish import models
from giant_autoops.settings import BASE_DIR
from giant_autoops.settings import LOGGING
from gpublish.tools import Mysql

import json
import datetime
import logging
import os
import sys
import traceback
import subprocess
# Create your views here.
logger = logging.getLogger("gpublish")
log_file = LOGGING['handlers']['gpublish']['filename']

@login_required
def index(request):
    return render(request, "release/index.html")

# 列出所有项目
raw_project_list = Project.objects.values_list("name")
project_list = []
for project in raw_project_list:
    project_list.append(project[0].strip())
# 列出机房
raw_idc_list = IDC.objects.values_list("name")
idc_list = []
for idc in raw_idc_list:
    idc_list.append(idc[0].strip())


@login_required
def update(request):
    # 开发提交的发布项目录入数据库
    if request.method == "GET":
        return render(request, "gpublish/update.html", globals())

    if request.method == "POST":
        d_project = request.POST.get("DeployProject", None)
        d_idc = request.POST.get("DeployRoom", None)
        d_version = request.POST.get("DeployVersion", None)[0:25]
        p_version = request.POST.get("PreVersion", None)
        d_notes = request.POST.get("DeployNotes", None)
        level = request.POST.get("publish_level", None)

        # 获取 git_url、 web_path
        git_url = Project.objects.values_list("git_url").filter(name=d_project)[0][0]
        web_path = Project.objects.values_list("web_path").filter(name=d_project)[0][0]

        # 录入数据库
        insert_r = models.MarkRelease(
            m_project=d_project,
            m_idc=d_idc,
            m_version=d_version,
            m_notes=d_notes,
            p_version=p_version,
            status=False,
            git_url=git_url,
            web_path=web_path,
            level=level
        )
        insert_r.save()
        return HttpResponseRedirect("/gpublish/list_publish/")


@login_required
def post_project(request):
    # 通过选中的项目取出此项目最近15天的历史版本
    if request.method == "POST":
        project = request.POST.get("project", None)
        # 列出此项目最近15天的历史版本
        d15 = datetime.datetime.now() - datetime.timedelta(days=15)
        raw_data = models.MarkRelease.objects.filter(m_project=project).filter(m_time__gt=d15)
        version_list = []
        for ver in raw_data:
            version_list.append(ver.m_version.strip())
        # 返回json格式
        ret_data = json.dumps({"preversion": version_list})
        return HttpResponse(ret_data)


@login_required
def list_publish(request):
    # 开发提交后集中展示，待发布
    publishs = models.MarkRelease.objects.all()
    return render(request, "gpublish/list.html", locals())


@login_required
def do_update(request, update_id):
    if request.method == "GET":
        publish = get_object_or_404(models.MarkRelease, pk=update_id)
        return render(request, "gpublish/do_update.html", locals())

    if request.method == "POST":
        do_project = request.POST.get("do_project")
        do_idc = request.POST.get("do_idc")
        do_version = request.POST.get("do_version")
        do_pversion = request.POST.get("do_pversion")
        m_time = request.POST.get("m_time")
        level = request.POST.get("publish_level")
        git_url = Project.objects.values_list("git_url").filter(name=do_project)[0][0]
        web_path = Project.objects.values_list("web_path").filter(name=do_project)[0][0]
        # 获取线上机器列表
        pro = Project.objects.get(name=do_project)
        assets = pro.asset_set.all()
        servers_online = []
        for server in assets:
            servers_online.append(server.private_ip1)

        # 获取灰度机器
        servers_test = []
        server_test = Project.objects.values_list("test_ip").filter(name=do_project)[0][0]
        servers_test.append(server_test)
        data = ""
        if do_version:
            if int(level) == 0:
                data += release(do_project, do_version, do_idc, servers_online, web_path, git_url)
            elif int(level) == 1:
                data += release(do_project, do_version, do_idc, servers_test, web_path, git_url)
        else:
            if int(level) == 0:
                data += release(do_project, do_pversion, do_idc, servers_online, web_path, git_url)
            elif int(level) == 1:
                data += release(do_project, do_pversion, do_idc, servers_test, web_path, git_url)
        if "失败" not in data or 'error' not in data or 'fail' not in data:
            t = datetime.datetime.strptime(m_time, "%Y年%m月%d日 %H:%M:%S")
            db = Mysql("giant_autoops")
            sql = "update release_markrelease set status=1 where m_time regexp '%s*'" % t
            db.exe_cursor(sql)
            db.db.commit()

        #return HttpResponseRedirect("/gpublish/list_publish/")
        return render(request, "gpublish/result.html", locals())


def release(project, version, m_room, servers, web_path, git_url=None):
    # 分发机代码存放
    web_base_dir = "/home/frank/webdir"

    cmd_git = "/usr/bin/git"
    project_list = os.listdir(web_base_dir)
    # 具体项目目录
    web_dir = os.path.join(web_base_dir, project)
    os.path.join(BASE_DIR, 'logs', )
    logger.info("这是分隔符".center(50, "#"))
    try:
        if project not in project_list:
            if version:
                git_clone_cmd = "%s clone --progress %s %s > %s 2>&1" % (cmd_git, git_url, web_dir, log_file)
                #
                logger.info("开始执行 %s" % git_clone_cmd)
                git_clone_res = subprocess.Popen(git_clone_cmd, stdout=subprocess.PIPE, shell=True)
                git_data = git_clone_res.stdout.read().decode().strip()
                git_reset_cmd = "cd %s;%s reset --hard %s" % (web_dir, cmd_git, version)
                #
                logger.info("开始执行 %s" % git_reset_cmd.split(';')[1])
                git_reset_res = subprocess.Popen(git_reset_cmd, stdout=subprocess.PIPE, shell=True)
                git_data += git_reset_res.stdout.read().decode().strip()
            else:
                git_clone_cmd = "%s clone --progress %s %s > %s 2>&1" % (cmd_git, git_url, web_dir, log_file)
                #
                logger.info("开始执行 %s" % git_clone_cmd)
                git_clone_res = subprocess.Popen(git_clone_cmd, stdout=subprocess.PIPE, shell=True)
                git_data = git_clone_res.stdout.read().decode().strip()
        else:
            if version:
                git_reset_cmd = "cd %s;%s reset --hard %s" % (web_dir, cmd_git, version)
                #
                logger.info("开始执行 %s" % git_reset_cmd.split(';')[1])
                git_reset_res = subprocess.Popen(git_reset_cmd, stdout=subprocess.PIPE, shell=True)
                git_data = git_reset_res.stdout.read().decode().strip()
            else:
                git_pull_cmd = "cd %s;%s pull" % (web_dir, cmd_git)
                #
                logger.info("开始执行 %s" % git_pull_cmd.split(';')[1])
                git_pull_res = subprocess.Popen(git_pull_cmd, stdout=subprocess.PIPE, shell=True)
                git_data = git_pull_res.stdout.read().decode().strip()
        logger.info(git_data)
        logger.info("git操作结束 !!!")

        rsync_log_file = os.path.join(web_base_dir, 'logs', 'rsync.log')
        logger.info("开始执行同步 ...")
        rsync_data = ""
        for server in servers:
            rsync_cmd = "rsync -vzrtopg --progress --exclude-from=%s/exclude-file %s %s:%s >%s" \
                        % (web_base_dir, web_dir, server.strip(), web_path, rsync_log_file)
            res = subprocess.Popen(rsync_cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE, shell=True)
            returncode = res.wait()
            if returncode == 0:
                rsync_data += "\n同步项目[%s]到[%s] %s 成功" % (project, m_room, server)
                logger.info("同步项目[%s]到[%s] %s 成功" % (project, m_room, server))
            else:
                rsync_data += "\n同步项目[%s]到[%s] %s 失败，原因：%s" % (project, m_room, server, res.stderr.read())
                logger.error("同步项目[%s]到[%s] %s 失败，原因：%s" % (project, m_room, server, res.stderr.read()))
        logger.info("同步结束 !!!")
        return_data = git_data + rsync_data
    except:
        return_data = traceback.format_exc()
    return return_data