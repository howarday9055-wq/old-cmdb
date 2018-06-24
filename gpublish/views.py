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
from gpublish.tools import run_task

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
        ## 列出机房
        # raw_idc_list = IDC.objects.values_list("name")
        # idc_list = []
        # for idc in raw_idc_list:
        #     idc_list.append(idc[0].strip())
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
def show_idc(request, project):
    # 根据选中的项目列出其所在的所有机房
    if request.method == "GET":
        pro = Project.objects.get(name=project)
        idc_list = []
        raws_idc = pro.asset_set.values_list("idc__name").distinct()
        for idc in raws_idc:
            idc_list.append(idc[0])
        idc_json_data = json.dumps({'idc_list': idc_list})
        return HttpResponse(idc_json_data)


@login_required
def list_publish(request):
    # 开发提交后集中展示，待发布
    allow_user_list = ['admin', 'dengchao', 'wangjialong', 'shiwenjun', 'zhangxinwang', 'liukui', 'mabo']
    if request.user.username not in allow_user_list:
        return render(request, "gpublish/403.html", {"username": request.user.username})
    publishs = models.MarkRelease.objects.all()
    return render(request, "gpublish/list.html", locals())


@login_required
def show_history_logs(request, version, level, strtime):
    history_logs = models.MarkRelease.objects.values_list("logs").filter(m_version=version).filter(level=level).filter(m_time=strtime)[0][0]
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
        assets = pro.asset_set.filter(idc__name=do_idc)
        servers_online = []
        for server in assets:
            servers_online.append(server.private_ip1)

        # 获取灰度机器
        servers_test = []
        server_test = Project.objects.values_list("test_ip").filter(name=do_project)[0][0]
        servers_test.append(server_test)

        # 通过show_idc.js可以省去下列两个if判断
        if len(servers_online) == 0:
            data = "%s没有此项目%s线上机器，请确认机房重新提交！" % (do_idc, do_project)
            return render(request, 'gpublish/result.html', locals())

        if len(servers_test) == 0:
            data = "%s没有此项目%s灰度机器，请确认机房重新提交！" % (do_idc, do_project)
            return render(request, 'gpublish/result.html', locals())

        # 拉取代码
        git_data = git_operation(do_project, do_version, git_url)
        if not git_data['status']:
            data = git_data['git_all_logs']
            return render(request, "gpublish/result.html", locals())

        # 目录设置
        web_base_dir = "/data/giant/webdir"
        exclude_dir = os.path.join(web_base_dir, 'exclude')
        if not os.path.isdir(exclude_dir):
            os.makedirs(exclude_dir, mode=0o755)
            logger.info("创建%s项目%s目录" % (do_project, exclude_dir))
        web_dir = os.path.join(web_base_dir, do_project)
        exclude_project_file = os.path.join(exclude_dir, do_project)
        if not os.path.isfile(exclude_project_file):
            with open(exclude_project_file, 'a') as f:
                f.write(".git\n")
            logger.info("创建%s项目exclude文件%s" % (do_project, exclude_project_file))
        remote_web_dir = web_path

        # 线上发布
        if int(level) == 0:
            rsync_result = ""
            rsync_data = ""
            hosts_list = []
            servers = ""
            for server in servers_online:
                servers = servers + server + ","
            hosts_list.append(servers)      # ['172.28.6.128, 172.28.6.129, ']
            rsync_task = dict(action=dict(module='synchronize',
                                          args='src=%s dest=%s delete=yes recursive=yes owner=yes group=yes perms=yes mode=push rsync_timeout=3 rsync_opts="--exclude-from=%s"' % (
                                          web_dir, remote_web_dir, exclude_project_file)))
            task_list = [rsync_task, ]
            result = run_task(hosts_list, task_list)
            for server in servers_online:
                if result[server]['rc'] == 0:
                    rsync_result += "同步[%s]项目到[%s]-[%s]机器...成功\n" % (do_project, do_idc, server)
                    rsync_data = rsync_data + "%s" % result[server]['result'] + "\n"
                    rsync_data += "同步[%s]项目到[%s]-[%s]机器...成功\n" % (do_project, do_idc, server)
                    logger.info(result[server]['result'])
                    logger.info("同步[%s]项目到[%s]-[%s]机器...成功" % (do_project, do_idc, server))
                else:
                    rsync_result += "同步[%s]项目到[%s]-[%s]机器...失败\n" % (do_project, do_idc, server)
                    rsync_result = rsync_result + "%s" % result[server]['result'] + "\n"
                    rsync_data += "同步[%s]项目到[%s]-[%s]机器...失败\n" % (do_project, do_idc, server)
                    rsync_data = rsync_data + result[server]['result'] + "\n"
                    logger.error("同步[%s]项目到[%s]-[%s]机器...失败" % (do_project, do_idc, server))
                    logger.error(result[server]['result'])
        # 灰度发布
        elif int(level) == 1:
            rsync_result = ""
            rsync_data = ""
            hosts_list = []
            servers = ""
            for server in servers_test:
                servers = servers + server + ","
            hosts_list.append(servers)      # ['172.28.6.128, ']
            rsync_task = dict(action=dict(module='synchronize',
                                          args='src=%s dest=%s recursive=yes owner=yes group=yes perms=yes mode=push rsync_timeout=3 rsync_opts="--exclude-from=%s"' % (
                                          web_dir, remote_web_dir, exclude_project_file)))

            task_list = [rsync_task, ]
            result = run_task(hosts_list, task_list)
            for server in servers_test:
                if result[server]['rc'] == 0:
                    rsync_result += "同步[%s]项目到[%s]-[%s]机器...成功\n" % (do_project, do_idc, server)
                    rsync_data = rsync_data + "%s" % result[server]['result'] + "\n"
                    rsync_data += "同步[%s]项目到[%s]-[%s]机器...成功\n" % (do_project, do_idc, server)
                    logger.info(result[server]['result'])
                    logger.info("同步[%s]项目到[%s]-[%s]机器...成功" % (do_project, do_idc, server))
                else:
                    rsync_result += "同步[%s]项目到[%s]-[%s]机器...失败\n" % (do_project, do_idc, server)
                    rsync_result = rsync_result + "%s" % result[server]['result'] + "\n"
                    rsync_data += "同步[%s]项目到[%s]-[%s]机器...失败\n" % (do_project, do_idc, server)
                    rsync_data = rsync_data + "%s" % result[server]['result'] + "\n"
                    logger.error("同步[%s]项目到[%s]-[%s]机器...失败" % (do_project, do_idc, server))
                    logger.error(result[server]['result'])

        # m_time时间格式转换
        dt = datetime.datetime.strptime(m_time, "%Y年%m月%d日 %H:%M:%S")
        post_time = dt.strftime("%Y-%m-%d %H:%M:%S")

        # 整个发布日志入库，用于查看日志
        try:
            history_log = git_data['git_all_logs'] + rsync_data
            rel = models.MarkRelease.objects.filter(m_version=do_version).filter(m_time=post_time).first()
            rel.logs = history_log
            rel.save()
            logger.info("发布日志录入数据库...成功")
        except Exception as e:
            logger.error("发布日志录入数据库...失败，原因：%s" % e)

        # 状态改为已发布
        if "失败" not in rsync_result or 'error' not in rsync_result or 'fail' not in rsync_result:
            # t = datetime.datetime.strptime(m_time, "%Y年%m月%d日 %H:%M:%S")
            # db = Mysql("giant_autoops")
            # sql = "update release_markrelease set status=1 where m_time regexp '%s*'" % t
            # db.exe_cursor(sql)
            # db.db.commit()
            try:
                models.MarkRelease.objects.filter(m_version=do_version).filter(m_time=post_time).update(status=1)
                logger.info("发布状态更改...成功")
            except Exception as e:
                logger.error("发布状态更改...失败，原因：%s" % e)


        data = rsync_result
        return render(request, "gpublish/result.html", locals())


def git_operation(project, version, git_url):
    logger.info("这是分割线".center(50, "#"))
    git_all_logs = ""   # git操作所有记录
    web_base_dir = "/data/giant/webdir"
    if not os.path.isdir(web_base_dir):
        os.makedirs(web_base_dir, mode=0o755)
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
            Repo.clone_from(git_url, web_dir, branch="master")

            # git reset --hard <version>
            repo = Repo(web_dir)
            git_all_logs += "执行git reset操作\n"
            logger.info("执行git reset操作")
            return_reset_data = repo.git.reset("--hard", version)
            git_all_logs += return_reset_data
            git_all_logs += "\n"
            logger.info(return_reset_data)
            status = True
        except Exception as e:
            git_all_logs += "执行git操作出现异常\n"
            logger.error("执行git操作出现异常")
            git_all_logs += e.stderr
            git_all_logs += "\n"
            logger.error(e)
            status = False

    else:
        # 项目已存在
        # git reset --hard <version>
        repo = Repo(web_dir)
        if repo.is_dirty():
            repo.git.reset("--hard", "--quiet")
            git_all_logs += "HEAD 已恢复到当前版本\n"
            logger.info("HEAD 已恢复到当前版本")
        try:
            git_all_logs += "执行git pull操作\n"
            logger.info("执行git pull操作")
            return_pull_data = repo.git.pull()
            git_all_logs += return_pull_data
            git_all_logs += "\n"
            git_all_logs += "执行git reset操作\n"
            logger.info("执行git reset操作")
            return_reset_data = repo.git.reset("--hard", version)
            git_all_logs += return_reset_data
            git_all_logs += "\n"
            logger.info(return_reset_data)
            status = True
        except Exception as e:
            git_all_logs += "执行git操作出现异常\n"
            logger.error("执行git操作出现异常")
            git_all_logs += e.stderr
            git_all_logs += "\n"
            logger.error(e)
            status = False
    res_chown = subprocess.Popen("chown -R nobody. %s" % web_dir, shell=True)
    res_chmod = subprocess.Popen("chmod -R 0755 %s" % web_dir, shell=True)
    if res_chown.wait() == 0 and res_chmod.wait() == 0:
        logger.info("%s目录的权限修改为nobody(0755)...成功" % web_dir)
    else:
        logger.info("%s目录的权限修改为nobody(0755)...失败" % web_dir)
    return {'git_all_logs': git_all_logs, 'status': status}

