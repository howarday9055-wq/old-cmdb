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
from gpublish.tools import rsync_distribute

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
def test_update(request):
    if request.method == "GET":
        project_set = Project.objects.values_list("name", "cn_name")
        project_list = []
        for item in project_set:
            project_list.append({
                "pro_name": item[0],
                "cn_name": item[1],
            })
        return render(request, "gpublish/test_update.html", locals())

    if request.method == "POST":
        test_project = request.POST.get("test_project")
        test_version = request.POST.get("test_version")[0:25]
        test_notes = request.POST.get("test_notes")

        # 获取 git_url、 web_path
        git_url = Project.objects.values_list("git_url").filter(name=test_project)[0][0]
        web_path = Project.objects.values_list("web_path").filter(name=test_project)[0][0]

        # 获取灰度机器
        servers_test = []
        server_test = Project.objects.values_list("test_ip").filter(name=test_project)[0][0]
        servers_test.append(server_test)
        html = """
        project: %s<br>
        version: %s<br>
        notes: %s<br>
        git_url: %s<br>
        web_path: %s<br>
        server: %s
        """ % (test_project, test_version, test_notes, git_url, web_path, server_test)
        # return HttpResponse(html)

        # 目录设置
        web_base_dir = "/data/giant/webdir/test_project"
        if not os.path.isdir(web_base_dir):
            os.makedirs(web_base_dir, mode=0o755)
        #
        exclude_dir = os.path.join(web_base_dir, 'exclude')
        if not os.path.isdir(exclude_dir):
            os.makedirs(exclude_dir, mode=0o755)
            logger.info("创建%s项目%s目录" % (test_project, exclude_dir))
        #
        web_dir = os.path.join(web_base_dir, test_project)
        #
        exclude_project_file = os.path.join(exclude_dir, test_project)
        if not os.path.isfile(exclude_project_file):
            with open(exclude_project_file, 'a') as f:
                f.write(".git\n")
                f.write(".svn\n")
            logger.info("创建%s项目exclude文件%s" % (test_project, exclude_project_file))
        #
        remote_web_dir = web_path

        # 拉取代码
        git_data = git_operation(test_project, test_version, git_url, web_base_dir)
        if not git_data['status']:
            data = git_data['git_all_logs']
            return render(request, "gpublish/test_result.html", locals())

        # 分发到机器
        rsync_result = "开始分发到测试机器...\n"
        logger.info("开始分发到测试机器...\n")
        for server in servers_test:
            rsync_output = rsync_distribute(web_dir, test_project, server, remote_web_dir, exclude_project_file)
            if rsync_output['rc'] == 0:
                rsync_result = rsync_result + rsync_output['result'] + "\n"
                rsync_result += "同步[%s]代码到[%s]机器...成功\n" % (test_project, rsync_output['server'])
                logger.info(rsync_output['result'])
                logger.info("同步[%s]代码到[%s]机器...成功" % (test_project, rsync_output['server']))
            else:
                rsync_result += "同步[%s]代码到[%s]机器...失败\n" % (test_project, rsync_output['server'])
                rsync_result = rsync_result + rsync_output['result'] + "\n"
                logger.error("同步[%s]代码到[%s]机器...失败" % (test_project, rsync_output['server']))
                logger.error(rsync_output['result'])
        data = git_data['git_head'] + rsync_result

        # 获取测试机器的机房
        pro = Project.objects.get(name=test_project)
        try:
            test_idc = pro.asset_set.values_list("idc__name").filter(private_ip1=servers_test[0])[0][0]
        except:
            test_idc = ""

        # 测试发布记录写入文件
        test_update_file = "%s_%s" % (test_project, test_version)
        test_update_dir = os.path.join(web_base_dir, 'logs')
        if not os.path.isdir(test_update_dir):
            os.makedirs(test_update_dir, mode=0o755)
        path_test_update_file = os.path.join(test_update_dir, test_update_file)
        with open(path_test_update_file, 'wb') as f:
            f.write(git_data["git_all_logs"].encode("utf-8"))
            f.write(rsync_result.encode("utf-8"))
            f.write(test_idc.encode("utf-8"))
            f.write("\n".encode("utf-8"))
        return render(request, "gpublish/test_result.html", locals())


@login_required
def update(request):
    # 开发提交的发布项目录入数据库
    if request.method == "GET":
        # 列出所有项目
        project_set = Project.objects.values_list("name", "cn_name")
        project_list = []
        for item in project_set:
            project_list.append({
                "pro_name": item[0],
                "cn_name": item[1],
            })
        return render(request, "gpublish/update.html", locals())

    if request.method == "POST":
        d_project = request.POST.get("DeployProject", None)
        d_idc = request.POST.get("DeployRoom", None)
        d_version = request.POST.get("DeployVersion", None)[0:25]
        d_notes = request.POST.get("DeployNotes", None)

        # 获取 git_url、 web_path
        git_url = Project.objects.values_list("git_url").filter(name=d_project)[0][0]
        web_path = Project.objects.values_list("web_path").filter(name=d_project)[0][0]

        # 录入数据库
        insert_r = models.MarkRelease(
            m_project=d_project,
            m_version=d_version,
            m_notes=d_notes,
            git_url=git_url,
            web_path=web_path,
            author=request.user.username
        )
        insert_r.save()
        return HttpResponseRedirect("/gpublish/list_publish/%s/" % d_project)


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
def list_publish(request, project=None):
    # 待发布以及发布历史
    if not project:
        allow_user_list = ['admin', 'dengchao', 'wangjialong', 'shiwenjun', 'zhangxinwang', 'liukui', 'mabo']
        if request.user.username not in allow_user_list:
            return render(request, "gpublish/403.html", {"username": request.user.username})

        publishs = models.MarkRelease.objects.all()
        return render(request, 'gpublish/list.html', locals())

    publishs = models.MarkRelease.objects.filter(m_project=project)
    return render(request, "gpublish/list.html", locals())


@login_required
def show_history_logs(request, version, strtime):
    history_logs = models.MarkRelease.objects.values_list("logs").filter(m_version=version).filter(m_time=strtime)[0][0]
    return HttpResponse(history_logs)


@login_required
def section_update(request, update_id):
    allow_user_list = ['admin', 'dengchao', 'wangjialong', 'shiwenjun', 'zhangxinwang', 'liukui', 'mabo']
    if request.user.username not in allow_user_list:
        return render(request, "gpublish/403.html", {"username": request.user.username})
    referer = request.META.get("HTTP_REFERER")
    if request.method == "GET":
        if referer and "/gpublish/list_publish" in referer:
            publish = get_object_or_404(models.MarkRelease, pk=update_id)
            flag = "g_huidu"
            return render(request, "gpublish/sec_update.html", locals())
        else:
            return render(request, "gpublish/404.html", {'referer': referer})

    if request.method == "POST":
        sec_project = request.POST.get("sec_project")
        sec_version = request.POST.get("sec_version")[0:25]
        m_time = request.POST.get("m_time")
        git_url = Project.objects.values_list("git_url").filter(name=sec_project)[0][0]
        remote_web_dir = Project.objects.values_list("web_path").filter(name=sec_project)[0][0]

        # 获取线上灰度机器
        servers_section = []
        server_section = Project.objects.values_list("section_ip").filter(name=sec_project)[0][0]
        servers_section.extend(server_section.split(","))
        servers_section.sort()

        # 目录设置
        web_base_dir = "/data/giant/webdir/online_project"
        if not os.path.isdir(web_base_dir):
            os.makedirs(web_base_dir, mode=0o755)
        #
        exclude_dir = os.path.join(web_base_dir, 'exclude')
        if not os.path.isdir(exclude_dir):
            os.makedirs(exclude_dir, mode=0o755)
            logger.info("创建%s项目%s目录" % (sec_project, exclude_dir))
        #
        web_dir = os.path.join(web_base_dir, sec_project)
        #
        exclude_project_file = os.path.join(exclude_dir, sec_project)
        if not os.path.isfile(exclude_project_file):
            with open(exclude_project_file, 'a') as f:
                f.write(".git\n")
                f.write(".svn\n")
            logger.info("创建%s项目exclude文件%s" % (sec_project, exclude_project_file))

        # 拉取代码
        git_data = git_operation(sec_project, sec_version, git_url, web_base_dir)
        if not git_data['status']:
            data = git_data['git_all_logs']
            return render(request, "gpublish/sec_result.html", locals())

        # 灰度发布
        hint = "开始分发到灰度机器...\n"
        logger.info("开始分发到灰度机器...\n")
        rsync_data = ""
        p = Pool(10)
        pool_result_list = []
        servers_str = ""  # 传送给模板
        for server in servers_section:
            servers_str = servers_str + server + "    "
            pool_result = p.apply_async(rsync_distribute,
                                        args=(web_dir, sec_project, server, remote_web_dir, exclude_project_file,))
            pool_result_list.append(pool_result)
        p.close()
        p.join()
        # 存入代码分发明细
        rsync_result_list = []
        for res in pool_result_list:
            rsync_result = res.get()
            if rsync_result['rc'] == 0:
                rsync_result_list.append(rsync_result['result'])    # 只要一次代码分发日志
                # rsync_data = rsync_data + "%s" % rsync_result['result'] + "\n"
                rsync_data += "同步[%s]项目到[%s]机器...成功\n" % (sec_project, rsync_result['server'])
                logger.info(rsync_result['result'])
                logger.info("同步[%s]项目到[%s]机器...成功" % (sec_project, rsync_result['server']))
            else:
                rsync_result_list.append("")
                rsync_data += "同步[%s]项目到[%s]机器...失败\n" % (sec_project, rsync_result['server'])
                rsync_data = rsync_data + rsync_result['result'] + "\n"
                logger.error("同步[%s]项目到[%s]机器...失败" % (sec_project, rsync_result['server']))
                logger.error(rsync_result['result'])


        # m_time时间格式转换
        dt = datetime.datetime.strptime(m_time, "%Y年%m月%d日 %H:%M:%S")
        post_time = dt.strftime("%Y-%m-%d %H:%M:%S")

        # 状态改为已发布
        if "失败" not in rsync_result:
            try:
                models.MarkRelease.objects.filter(m_version=sec_version).filter(m_time=post_time).update(if_section=1)
                models.MarkRelease.objects.filter(m_version=sec_version).filter(m_time=post_time).update(sec_publisher=request.user.username)
                logger.info("灰度状态更改已灰度...成功")
            except Exception as e:
                logger.error("灰度状态更改已灰度...失败，原因：%s" % e)

        # 灰度发布记录写入文件
        sec_update_file = "%s_%s_%s" % (sec_project, sec_version, dt.strftime("%Y%m%d%H%M%S"))
        sec_update_dir = os.path.join(web_base_dir, 'logs')
        if not os.path.isdir(sec_update_dir):
            os.makedirs(sec_update_dir, mode=0o755)
        path_sec_update_file = os.path.join(sec_update_dir, sec_update_file)
        with open(path_sec_update_file, 'wb') as f:                        # encode("str")
            f.write(git_data["git_all_logs"].encode("utf-8"))              # 将字符串转换成bytes类型
            f.write(rsync_data.encode("utf-8"))                              # 将bytes类型转换成字符串类型
            f.write("\n".encode("utf-8"))

        data = git_data['git_head'] + hint + rsync_result_list[0] + rsync_data
        return render(request, "gpublish/sec_result.html", locals())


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
        do_version = request.POST.get("do_version")
        m_time = request.POST.get("m_time")
        git_url = Project.objects.values_list("git_url").filter(name=do_project)[0][0]
        web_path = Project.objects.values_list("web_path").filter(name=do_project)[0][0]

        # 获取线上机器列表
        servers_online = []
        pro = Project.objects.get(name=do_project)
        ip_set = pro.asset_set.values_list("private_ip1")
        for ip in ip_set:
            servers_online.append(ip[0])
        servers_online.sort()

        # 目录设置
        web_base_dir = "/data/giant/webdir/online_project"
        if not os.path.isdir(web_base_dir):
            os.makedirs(web_base_dir, mode=0o755)
        #
        exclude_dir = os.path.join(web_base_dir, 'exclude')
        if not os.path.isdir(exclude_dir):
            os.makedirs(exclude_dir, mode=0o755)
            logger.info("创建%s项目%s目录" % (do_project, exclude_dir))
        #
        web_dir = os.path.join(web_base_dir, do_project)
        #
        exclude_project_file = os.path.join(exclude_dir, do_project)
        if not os.path.isfile(exclude_project_file):
            with open(exclude_project_file, 'a') as f:
                f.write(".git\n")
                f.write(".svn\n")
            logger.info("创建%s项目exclude文件%s" % (do_project, exclude_project_file))
        #
        remote_web_dir = web_path

        # 拉取代码
        git_data = git_operation(do_project, do_version, git_url, web_base_dir)
        if not git_data['status']:
            data = git_data['git_all_logs']
            return render(request, "gpublish/result.html", locals())

        # 线上发布
        hint = "开始分发到线上机器...\n"
        logger.info("开始分发到线上机器...\n")
        rsync_data = ""
        p = Pool(50)
        pool_result_list = []
        for server in servers_online:
            pool_result = p.apply_async(rsync_distribute, args=(web_dir, do_project, server, remote_web_dir, exclude_project_file, ))
            pool_result_list.append(pool_result)
        p.close()
        p.join()
        rsync_result_list = []
        for res in pool_result_list:
            rsync_result = res.get()
            if rsync_result['rc'] == 0:
                rsync_result_list.append(rsync_result['result'])
                # rsync_data = rsync_data + "%s" % rsync_result['result'] + "\n"
                rsync_data += "同步[%s]项目到[%s]机器...成功\n" % (do_project, rsync_result['server'])
                logger.info(rsync_result['result'])
                logger.info("同步[%s]项目到[%s]机器...成功" % (do_project, rsync_result['server']))
            else:
                rsync_result_list.append("")
                rsync_data += "同步[%s]项目到[%s]机器...失败\n" % (do_project, rsync_result['server'])
                rsync_data = rsync_data + rsync_result['result'] + "\n"
                logger.error("同步[%s]项目到[%s]机器...失败" % (do_project, rsync_result['server']))
                logger.error(rsync_result['result'])

        # m_time时间格式转换
        dt = datetime.datetime.strptime(m_time, "%Y年%m月%d日 %H:%M:%S")
        post_time = dt.strftime("%Y-%m-%d %H:%M:%S")

        # 整个发布日志入库，用于查看日志
        try:
            history_log = git_data['git_all_logs'] + rsync_result_list[0] + rsync_data
            rel = models.MarkRelease.objects.filter(m_version=do_version).filter(m_time=post_time).first()
            rel.logs = history_log
            rel.save()
            logger.info("发布日志录入数据库...成功")
        except Exception as e:
            logger.error("发布日志录入数据库...失败，原因：%s" % e)

        # 状态改为已发布
        if "失败" not in rsync_data:
            try:
                models.MarkRelease.objects.filter(m_version=do_version).filter(m_time=post_time).update(if_online=1)
                models.MarkRelease.objects.filter(m_version=do_version).filter(m_time=post_time).update(full_publisher=request.user.username)
                logger.info("发布状态更改...成功")
            except Exception as e:
                logger.error("发布状态更改...失败，原因：%s" % e)

        data = git_data['git_head'] + hint + rsync_result_list[0] + rsync_data
        return render(request, "gpublish/result.html", locals())


def git_operation(project, version, git_url, web_base_dir):
    logger.info("这是分割线".center(30, "#"))
    git_all_logs = ""   # git操作所有记录
    git_head = ""       # 记录更新HEAD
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
            git_head = git_head + return_reset_data + "\n"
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
            return {'git_all_logs': git_all_logs, 'git_head': git_head, 'status': status}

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
            logger.info(return_pull_data)
            git_all_logs += return_pull_data
            git_all_logs += "\n"
            git_all_logs += "执行git reset操作\n"
            logger.info("执行git reset操作")
            return_reset_data = repo.git.reset("--hard", version)
            git_head = git_head + return_reset_data + "\n"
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
            return {'git_all_logs': git_all_logs, 'git_head': git_head, 'status': status}

    if project in ["PAY_V4", "mpayq_new", "risk-credit", "risk-api", "risk-api-old", ]:
        res_chown = subprocess.Popen("chown -R ptweb. %s" % web_dir, stdout=subprocess.PIPE, stderr=subprocess.PIPE,
                                     shell=True)
        res_chmod = subprocess.Popen("chmod -R 0775 %s" % web_dir, stdout=subprocess.PIPE, stderr=subprocess.PIPE,
                                     shell=True)
        if res_chown.wait() == 0 and res_chmod.wait() == 0:
            logger.info("%s目录的权限修改为ptweb[0775]...成功" % web_dir)
        else:
            logger.error("%s目录的权限修改为ptweb[0775]...失败" % web_dir)
            logger.error(res_chown.stderr.read().decode())
            logger.error(res_chmod.stderr.read().decode())
    else:
        res_chown = subprocess.Popen("chown -R nobody. %s" % web_dir, stdout=subprocess.PIPE, stderr=subprocess.PIPE,
                                     shell=True)
        if res_chown.wait() == 0:
            logger.info("%s目录的权限修改为nobody...成功" % web_dir)
        else:
            logger.error("%s目录的权限修改为nobody...失败" % web_dir)
            logger.error(res_chown.stdout.read().decode())
    return {'git_all_logs': git_all_logs, 'git_head': git_head, 'status': status}


@login_required
def project_list(request):
    pro_infos = Project.objects.all()
    return render(request, 'gpublish/project_list.html', locals())
