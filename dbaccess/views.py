from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth.decorators import login_required
from django.contrib.auth.models import User
from django.contrib import messages
from django.urls import reverse
from django.http import HttpResponse, JsonResponse
from multiprocessing import Pool
from dbaccess import models
from tools import git_operation
from tools.dbaccess_release import *
from tools import allow_dbaccess_user, isValidDate
from gpublish.tools import rsync_distribute
import logging
import os, subprocess

# Create your views here.

logger = logging.getLogger("dbaccess")


# 项目列表页面
@login_required
def db_projects_list(request):
    db_projects_all = models.DBAccessProjects.objects.all()
    return render(request, 'dbaccess/projects_list.html', locals())


# 提交页面
@login_required
def submit_release(request):
    if request.method == "GET":
        db_projects_all = models.DBAccessProjects.objects.all()
        return render(request, 'dbaccess/submit_release.html', locals())

    if request.method == "POST":
        submit_project = request.POST.get('submit_project')
        submit_git_version = request.POST.get('submit_git_version')[0:25]
        submit_web_version = request.POST.get('submit_web_version')
        submit_bin_version = request.POST.get('submit_bin_version')
        submit_content = request.POST.get('submit_content')
        
        # 校验sumit_web_version是否合法
        submit_result = isValidDate(submit_web_version)
        if submit_result[0] == 1:
            messages.add_message(request, messages.ERROR, "代码版本号(%s)不合法" % submit_web_version)
            return redirect(reverse('dbaccess:submit_release'))
        
        # 确保同一个项目git commit唯一性
        exist_git_version_set = models.PublishRecords.objects.values_list('git_version').filter(pproject=submit_project)
        if len(exist_git_version_set) > 0:
            exist_git_version_list = []
            for ev in exist_git_version_set:
                exist_git_version_list.append(ev[0])
            if submit_git_version in exist_git_version_list:
                messages.add_message(request, messages.ERROR, "Git Commit(%s)已存在" % submit_git_version)
        
        # 将提交数据写入PublishRecords
        try:
            pr = models.PublishRecords(
                pproject=submit_project,
                git_version=submit_git_version,
                web_version=submit_web_version,
                bin_version=submit_bin_version,
                pcontent=submit_content,
                submitter=User.objects.get(username=request.user.username).first_name
            )
            pr.save()
        except Exception as e:
            logger.error("数据写入PublishRecords...错误，原因：%s" % e)
        return redirect(reverse('dbaccess:db_publishes_list'), args=(submit_project,))


# 已提交的发布列表
@login_required
def db_publishes_list(request, project=None):
    # 允许指定用户访问
    if request.user.username not in allow_dbaccess_user:
        return render(request, 'dbaccess/403.html', {'username': User.objects.get(username=request.user.username).first_name})
    # 展示同一个项目的发布列表
    if project:
        publishes = models.PublishRecords.objects.filter(pproject=project)
        return render(request, 'dbaccess/publishes_list.html', locals())
    publishes = models.PublishRecords.objects.all()
    return render(request, 'dbaccess/publishes_list.html', locals())


# 发布页面
@login_required
def release_project(request, project_id):
    # 允许指定用户访问
    if request.user.username not in allow_dbaccess_user:
        return render(request, 'dbaccess/403.html', {'username': User.objects.get(username=request.user.username).first_name})

    referer = request.META.get("HTTP_REFERER")
    if request.method == "GET":
        if referer and "/dbaccess/list/publishes" in referer:
            publish = get_object_or_404(models.PublishRecords, pk=project_id)
            return render(request, "dbaccess/release_project.html", locals())
        else:
            return render(request, "dbaccess/404.html", locals())

    if request.method == "POST":
        # ######################################获取数据######################################
        # 获取POST数据
        r_project = request.POST.get("release_project")
        r_git_version = request.POST.get("release_git_version")
        r_web_version = request.POST.get("release_web_version")
        r_bin_version = request.POST.get("release_bin_version")

        # 根据project从DBAccessProjects获取相关数据
        project_ins = models.DBAccessProjects.objects.get(project=r_project)
        git_url = project_ins.git_url
        git_branch = project_ins.git_branch
        web_path = project_ins.web_path
        link_bin = project_ins.bin_name     # 将二进制版本链接到此文件
        web_hosts = []  # 发布机器
        for host in project_ins.web_hosts.all():
            web_hosts.append(host.ip)

        # ######################################目录设置######################################
        # 线上代码的基本目录
        web_base_dir = "/data/giant/webdir/online_project"
        if not os.path.isdir(web_base_dir):
            os.makedirs(web_base_dir, mode=0o755)
            logger.info("创建目录：%s" % web_base_dir)
        # 排除分发文件的基本目录
        exclude_dir = os.path.join(web_base_dir, 'exclude')
        if not os.path.isdir(exclude_dir):
            os.makedirs(exclude_dir, mode=0o755)
            logger.info("创建目录：%s" % exclude_dir)
        # 线上代码目录路径
        web_dir = os.path.join(web_base_dir, r_project)
        # 排除文件路径
        exclude_project_file = os.path.join(exclude_dir, r_project)
        if not os.path.isfile(exclude_project_file):
            with open(exclude_project_file, 'a') as f:
                f.write(".git\n")
                f.write(".svn\n")
                f.write(".gitignore\n")
            logger.info("创建文件：%s" % exclude_project_file)

        # ######################################从git仓库拉取代码######################################
        git_result = git_operation(r_project, git_url, r_git_version, git_branch, web_base_dir)
        if not git_result['status']:
            data1 = git_result['git_all_logs']
            return render(request, 'dbaccess/release_project_result.html', locals())

        # ######################################代码处理(解压、权限)######################################
        # 解压二进制文件
        zip_bin_file_path = os.path.join(web_base_dir, r_project, r_web_version, r_bin_version + '.zip')
        # 解压文件存储目录
        new_web_dir = os.path.join(web_dir, r_web_version, r_project)
        unzip_result = unzip_file(zip_bin_file_path, new_web_dir)
        if unzip_result['RC'] == 0:
            logger.info("文件：%s...解压成功" % zip_bin_file_path)
            bin_file_path = os.path.join(new_web_dir, r_bin_version)
            res_chmod = subprocess.Popen("chmod +x %s" % bin_file_path, stdout=subprocess.PIPE, stderr=subprocess.PIPE,
                                         shell=True)
            if res_chmod.wait() == 0:
                logger.info("文件：%s，授予执行权限...成功" % bin_file_path)
            else:
                logger.error("文件：%s，授予执行权限...失败" % bin_file_path)
                logger.error(res_chmod.stdout.read().decode())
        else:
            logger.error("文件：%s...解压失败：%s" % (zip_bin_file_path, unzip_result['RETURN']))

        # 记录版本号
        version_path = os.path.join(new_web_dir, "GVersion.txt")
        logger.info("版本号写入GVersion.txt")
        with open(version_path, "w") as f:
            f.write(r_git_version)
            f.write("\n")

        # ######################################发布线上######################################
        hint = "开始分发到线上机器...\n"
        logger.info("开始分发到线上机器...\n")
        rsync_data = ""     # 记录分发文件到机器的结果
        # 进程池
        p = Pool(50)
        pool_result_list = []
        for host in web_hosts:
            pool_result = p.apply_async(rsync_distribute,
                                        args=(new_web_dir, r_project, host, web_path, exclude_project_file,))
            pool_result_list.append(pool_result)
        p.close()
        p.join()
        rsync_file_list = []        # 分发文件详情
        for res in pool_result_list:
            rsync_result = res.get()    # 执行rsync_distribute返回的结果
            if rsync_result['rc'] == 0:
                rsync_file_list.append(rsync_result['result'])
                rsync_data += "同步[%s]项目到[%s]机器...成功\n" % (r_project, rsync_result['server'])
                logger.info(rsync_result['result'])
                logger.info("同步[%s]项目到[%s]机器...成功" % (r_project, rsync_result['server']))
            else:
                rsync_result_list.append("")
                rsync_data += "同步[%s]项目到[%s]机器...失败\n" % (r_project, rsync_result['server'])
                rsync_data = rsync_data + rsync_result['result'] + "\n"
                logger.error("同步[%s]项目到[%s]机器...失败" % (r_project, rsync_result['server']))
                logger.error(rsync_result['result'])

        # ######################################软链接以及重启服务######################################
        bin_name = models.DBAccessProjects.objects.get(project=r_project).bin_name
        remote_cmd_result = ''
        for host in web_hosts:
            # 停止服务
            stop_cmd = 'killall -9 %s' % r_project
            stop_cmd_res = remote_command(host, stop_cmd)
            if stop_cmd_res['RC'] == 0:
                remote_cmd_result += "%s: 执行%s成功\n" % (host, stop_cmd)
                logger.info("%s: 执行%s成功" % (host, stop_cmd))
            else:
                remote_cmd_result += "%s: 执行%s失败...%s\n" % (host, stop_cmd, stop_cmd_res['RETURN'])
                logger.error("%s: 执行%s失败...%s" % (host, stop_cmd, stop_cmd_res['RETURN']))
            # 做软链接
            cmd = 'cd %s;ln -sf %s %s' % (os.path.join(web_path, r_project), r_bin_version, bin_name)
            res = remote_command(host, cmd)
            if res['RC'] == 0:
                remote_cmd_result += "%s: 执行%s成功\n" % (host, cmd)
                logger.info("%s: 执行%s成功" % (host, cmd))
            else:
                remote_cmd_result += "%s: 执行%s失败...%s\n" % (host, cmd, res['RETURN'])
                logger.error("%s: 执行%s失败...%s" % (host, cmd, res['RETURN']))
            # 启动服务
            start_cmd = 'cd %s;./%s -d' % (os.path.join(web_path, r_project), bin_name)
            start_cmd_res = remote_command(host, start_cmd)
            if start_cmd_res['RC'] == 0:
                remote_cmd_result += "%s: 执行%s成功\n" % (host, start_cmd)
                logger.info("%s: 执行%s成功" % (host, start_cmd))
            else:
                remote_cmd_result += "%s: 执行%s失败...%s\n" % (host, start_cmd, start_cmd_res['RETURN'])
                logger.error("%s: 执行%s失败...%s" % (host, start_cmd, start_cmd_res['RETURN']))

        # ######################################日志记录######################################
        # 发布日志写入PublishRecords
        try:
            release_log = git_result['git_all_logs'] + rsync_file_list[0] + rsync_data + remote_cmd_result
            models.PublishRecords.objects.filter(pproject=r_project).filter(git_version=r_git_version).update(
                plogs=release_log,
                if_online=1,
                publisher=User.objects.get(username=request.user.username).first_name
            )
            logger.info("发布日志、发布状态、发布相关写入数据库...成功")
        except Exception as e:
            logger.error("发布日志、发布状态、发布相关写入数据库...失败，原因：%s" % e)

        data1 = git_result['git_head']
        data2 = hint
        data3 = rsync_file_list[0]
        data4 = rsync_data + remote_cmd_result
        return render(request, 'dbaccess/release_project_result.html', locals())