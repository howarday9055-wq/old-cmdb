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
from multiprocessing import Process
from multiprocessing import Pool
from git import Repo
# Create your views here.
logger = logging.getLogger("gpublish")
log_file = LOGGING['handlers']['gpublish']['filename']

@login_required
def index(request):
    return render(request, "release/index.html")


@login_required
def update(request):
    # 开发提交的发布项目录入数据库
    if request.method == "GET":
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
        return render(request, "gpublish/update.html", locals())

    if request.method == "POST":
        d_project = request.POST.get("DeployProject", None)
        d_idc = request.POST.get("DeployRoom", None)
        d_version = request.POST.get("DeployVersion", None)[0:25]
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
            status=False,
            git_url=git_url,
            web_path=web_path,
            level=level
        )
        insert_r.save()
        return HttpResponseRedirect("/gpublish/list_publish/")


@login_required
def post_project(request):
    # 通过选中的项目取出此项目最近15天的历史版本，此功能废弃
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
    allow_user_list = ['admin', 'dengchao', 'wangjialong', 'shiwenjun', 'zhangxinwang', 'liukui', 'mabo']
    if request.user.username not in allow_user_list:
        return render(request, "gpublish/403.html", {"username": request.user.username})
    publishs = models.MarkRelease.objects.all()
    return render(request, "gpublish/list.html", locals())


@login_required
def show_history_logs(request, version, level):
    history_logs = models.MarkRelease.objects.values_list("logs").filter(m_version=version).filter(level=level)[0][0]
    return HttpResponse(history_logs)


@login_required
def do_update(request, update_id):
    allow_user_list = ['admin', 'dengchao', 'wangjialong', 'shiwenjun', 'zhangxinwang', 'liukui', 'mabo']
    if request.user.username not in allow_user_list:
        return render(request, "gpublish/403.html", {"username": request.user.username})
    referer = request.META.get('HTTP_REFERER')
    if request.method == "GET":
        if referer and "/gpublish/list_publish" in referer:
            publish = get_object_or_404(models.MarkRelease, pk=update_id)
            return render(request, "gpublish/do_update.html", locals())
        else:
            return render(request, "gpublish/404.html", {'referer': referer})

    if request.method == "POST":
        do_project = request.POST.get("do_project")
        do_idc = request.POST.get("do_idc")
        do_version = request.POST.get("do_version")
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

        if do_version:
            # 拉取代码
            git_data = git_operation(do_project, do_version, git_url)

            if int(level) == 0:
                p = Pool(10)
                release_history = ""
                release_data = ""
                for server in servers_online:
                    res = p.apply_async(release, args=(do_project, do_idc, server, web_path, ))
                    ret_data = res.get()
                    release_data += ret_data["rsync_data"]
                    release_history += ret_data["release_history"]

                p.close()
                p.join()
            elif int(level) == 1:
                ret_data = release(do_project, do_idc, server_test, web_path, )
                release_data = ret_data['rsync_data']
                release_history = ret_data["release_history"]

        # 整个发布日志入库，用于查看日志
        history_log = git_data + release_history
        rel = models.MarkRelease.objects.get(m_version=do_version)
        rel.logs = history_log
        rel.save()

        # 状态改为已发布
        if "失败" not in release_data or 'error' not in release_data or 'fail' not in release_data:
            t = datetime.datetime.strptime(m_time, "%Y年%m月%d日 %H:%M:%S")
            db = Mysql("giant_autoops")
            sql = "update release_markrelease set status=1 where m_time regexp '%s*'" % t
            db.exe_cursor(sql)
            db.db.commit()

        data = release_data
        return render(request, "gpublish/result.html", locals())


def git_operation(project, version, git_url):
    logger.info("这是分割线".center(50, "#"))
    git_all_logs = ""   # git操作所有记录
    web_base_dir = "/data/giant/webdir"
    if not os.path.isdir(web_base_dir):
        os.makedirs(web_base_dir, mode0o755)
        git_all_logs += "建立web[%s]目录\n" % web_base_dir
    # 已经存在的项目
    project_list = os.listdir(web_base_dir)
    # 项目代码目录
    web_dir = os.path.join(web_base_dir, project)

    if project not in project_list:
        # 项目第一次更新
        try:
            # git clone
            git_all_logs += "执行git clone操作\n"
            logger.info("执行git clone操作")
            Repo.clone_from(git_url, web_dir)
        except Exception as e:
            git_all_logs += "执行git clone操作出现异常\n"
            logger.error("执行git clone操作出现异常")
            git_all_logs += e
            git_all_logs += "\n"
            logger.error(e)
        # git reset --hard <version>
        repo = Repo(web_dir)
        try:
            git_all_logs += "执行git reset操作\n"
            logger.info("执行git reset操作")
            return_reset_data = repo.git.reset("--hard", version)
            git_all_logs += return_reset_data
            git_all_logs += "\n"
            logger.info(return_reset_data)
        except Exception as e:
            git_all_logs += "执行git reset操作出现异常\n"
            logger.error("执行git reset操作出现异常")
            git_all_logs += e
            git_all_logs += "\n"
            logger.error(e)
    else:
        # 项目已存在
        # git reset --hard <version>
        repo = Repo(web_dir)
        if repo.is_dirty():
            repo.git.reset("--hard", "--quiet")
            git_all_logs += "HEAD 已恢复到当前版本\n"
            logger.info("HEAD 已恢复到当前版本")
        try:
            git_all_logs += "执行git reset操作\n"
            logger.info("执行git reset操作")
            return_reset_data = repo.git.reset("--hard", version)
            git_all_logs += return_reset_data
            git_all_logs += "\n"
            logger.info(return_reset_data)
        except Exception as e:
            git_all_logs += "执行git reset操作出现异常\n"
            logger.error("执行git reset操作出现异常")
            git_all_logs += e
            git_all_logs += "\n"
            logger.error(e)
    return git_all_logs


def release(project, m_room, server, web_path):
    # 分发机代码存放
    web_base_dir = "/data/giant/webdir"
    if not os.path.isdir(web_base_dir):
        os.makedirs(web_base_dir, mode=0o755)

    release_history = ""    # 存储本次操作，用于历史查看
    ret = subprocess.Popen("chown -R nobody. %s" % web_base_dir, shell=True)
    if ret.wait() == 0:
        logger.info("%s项目的权限修改为nobody成功" % project)
        release_history += "%s项目的权限修改为nobody成功" % project
        release_history += "\n"
    else:
        logger.warnning("%s项目的权限修改为nobody失败" % project)
        release_history += "%s项目的权限修改为nobody失败" % project
        release_history += "\n"
    # 具体项目目录
    web_dir = os.path.join(web_base_dir, project)
    exclude_dir = os.path.join(web_base_dir, 'exclude')
    if not os.path.isdir(exclude_dir):
        os.mkdir(exclude_dir, mode=0o755)
    exclude_file = os.path.join(web_base_dir, 'exclude', project)
    if not os.path.isfile(exclude_file):
        with open(exclude_file, 'a') as f:
            f.write(".git\n")
            f.write(".svn\n")
            f.write(".svn2\n")
    ##### 要配置哪些文件不需要发版

    try:
        rsync_log_file = os.path.join(web_base_dir, 'logs', 'rsync.log')
        rsync_log_dir = os.path.join(web_base_dir, 'logs')
        if not os.path.isdir(rsync_log_dir):
            os.mkdir(rsync_log_dir)
        f = open(rsync_log_file, 'a')
        f.write("同步项目[%s]到%s开始..." % (project, server))
        f.write("\n")
        f.close()
        logger.info("同步项目[%s]到%s开始..." % (project, server))
        release_history += "同步项目[%s]到%s开始..." % (project, server)
        release_history += "\n"
        rsync_cmd = "rsync -vzrtopg --progress --exclude-from=%s %s %s:%s >> %s" \
                    % (exclude_file, web_dir, server.strip(), web_path, rsync_log_file)
        res = subprocess.Popen(rsync_cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE, shell=True)
        returncode = res.wait()
        if returncode == 0:
            rsync_data = "同步项目[%s]到[%s] %s 成功\n" % (project, m_room, server)
            logger.info("同步项目[%s]到[%s] %s 成功" % (project, m_room, server))
            release_history += "同步项目[%s]到[%s] %s 成功" % (project, m_room, server)
            release_history += "\n"

            logger.info("同步项目[%s]到%s结束!" % (project, server))
            release_history += "同步项目[%s]到%s结束!" % (project, server)
            release_history += "\n"
            f = open(rsync_log_file, 'a')
            f.write("同步项目[%s]到%s结束!" % (project, server))
            f.write("\n")
            f.write("\n")
            f.close()
        else:
            rsync_data = "同步项目[%s]到[%s] %s 失败，原因：%s\n" % (project, m_room, server, res.stderr.read())
            logger.error("同步项目[%s]到[%s] %s 失败，原因：%s" % (project, m_room, server, res.stderr.read()))
            release_history += "同步项目[%s]到[%s] %s 失败，原因：%s" % (project, m_room, server, res.stderr.read())
            release_history += "\n"
        return_data = rsync_data
    except:
        return_data = traceback.format_exc()
    return {"release_history": release_history, "rsync_data": return_data}
